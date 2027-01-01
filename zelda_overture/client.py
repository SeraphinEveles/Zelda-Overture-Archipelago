"""Zelda: Overture client. Sits between the Archipelago server and the quest running in ZQuest Classic.

The quest connects to ws://127.0.0.1:17794 and both sides exchange short text messages:
  quest -> client   HELLO <seed> <items received> | CHECK <code> | GOAL | MAP <level, 0 = overworld>
  client -> quest   SEED <id> <triforce> <money caves> <no any-level keys> <shop checks> | ITEM <index> <code> | DONE <code> | TEXT <message>
"""
import asyncio
import logging
from typing import Any

import Utils
from CommonClient import ClientCommandProcessor, CommonContext, get_base_parser, gui_enabled, handle_url_arg, \
    logger, server_loop
from NetUtils import ClientStatus

from .data import GAME

PORT = 17794


def ascii_text(text: str, limit: int = 60) -> str:
    return "".join(c if " " <= c <= "~" else "?" for c in text)[:limit]


class OvertureCommandProcessor(ClientCommandProcessor):
    def _cmd_quest(self) -> None:
        """Show whether the quest is connected."""
        if not self.ctx.quest:
            self.output("The quest is not connected. Start Zelda: Overture AP in ZQuest Classic and load your save.")
        elif self.ctx.warned_seed and not self.ctx.quest_ready:
            self.output("The quest is connected, but its save file belongs to a different seed. "
                        "Start a new save file for this one.")
        elif not self.ctx.quest_ready:
            self.output("The quest is connected. Waiting for the Archipelago server.")
        else:
            self.output("The quest is connected.")


class OvertureContext(CommonContext):
    game = GAME
    command_processor = OvertureCommandProcessor
    items_handling = 0b111

    def __init__(self, server_address: str | None, password: str | None) -> None:
        super().__init__(server_address, password)
        self.quest: Any = None
        self.quest_ready = False
        self.sent_items = 0
        self.slot_data: dict[str, Any] = {}
        self.quest_checks: set[int] = set()
        self.last_hello: tuple[int, int] | None = None
        self.warned_seed = False
        self.level: int | None = None

    async def server_auth(self, password_requested: bool = False) -> None:
        if password_requested and not self.password:
            await super().server_auth(password_requested)
        await self.get_username()
        await self.send_connect()

    def on_package(self, cmd: str, args: dict) -> None:
        if cmd == "Connected":
            self.slot_data = args["slot_data"]
            asyncio.create_task(self.greet_quest())
        elif cmd == "ReceivedItems":
            asyncio.create_task(self.push_items())
        elif cmd == "RoomUpdate" and args.get("checked_locations"):
            asyncio.create_task(self.push_done(args["checked_locations"]))

    def on_print_json(self, args: dict) -> None:
        super().on_print_json(args)
        if args.get("type") == "ItemSend" and args["item"].player == self.slot and args["receiving"] != self.slot:
            item = self.item_names.lookup_in_slot(args["item"].item, args["receiving"])
            asyncio.create_task(self.tell(f"TEXT Sent {item} to {self.player_names[args['receiving']]}"))

    async def disconnect(self, allow_autoreconnect: bool = False) -> None:
        self.quest_ready = self.warned_seed = False
        await super().disconnect(allow_autoreconnect)

    # --- quest side ---
    async def tell(self, message: str) -> None:
        if self.quest is None:
            return
        try:
            await self.quest.send(ascii_text(message, 100))
        except Exception as error:  # the quest closed; it reconnects by itself
            logger.debug("Quest send failed: %s", error)

    async def greet_quest(self) -> None:
        """Answer the quest's HELLO, once both the quest and the server are connected."""
        if not self.quest or self.last_hello is None or self.slot is None or not self.slot_data:
            return
        seed, have = self.last_hello
        if seed and seed != self.slot_data["seed_id"]:
            self.quest_ready = False
            if not self.warned_seed:
                self.warned_seed = True
                logger.error("This save file belongs to a different seed. Start a new save file for this one.")
                await self.tell("TEXT Wrong save file for this seed!")
            return
        await self.tell(f"SEED {self.slot_data['seed_id']} {self.slot_data['triforce_pieces_required']} "
                        f"{self.slot_data['money_caves']} {self.slot_data.get('no_any_keys', 0)} "
                        f"{self.shop_mode()}")
        if not seed:
            return  # a new save file: it stores the seed and says HELLO again
        if not self.quest_ready:
            logger.info("Quest connected.")
        self.sent_items = have
        self.quest_ready = True
        await self.push_done(self.checked_locations)
        await self.push_items()
        await self.flush_checks()
        await self.push_level()

    async def push_items(self) -> None:
        if not self.quest_ready:
            return
        while self.quest_ready and self.sent_items < len(self.items_received):
            index = self.sent_items
            self.sent_items += 1
            await self.tell(f"ITEM {index} {self.items_received[index].item}")

    async def push_done(self, codes: Any) -> None:
        if self.quest_ready:
            for code in codes:
                await self.tell(f"DONE {code}")

    async def flush_checks(self) -> None:
        if self.slot is not None and self.quest_ready:
            new = self.quest_checks & self.missing_locations
            if new:
                await self.check_locations(new)

    def shop_mode(self) -> int:
        """0 = no shop checks, 1 = all of them, 2 = only the cheap items, 3 = only the expensive ones."""
        if not self.slot_data.get("shop_checks", 1):
            return 0
        cheap, expensive = (self.slot_data.get(f"{kind}_shop_checks", 1) for kind in ("cheap", "expensive"))
        return (1 if expensive else 2) if cheap else (3 if expensive else 0)

    async def push_level(self) -> None:
        """Share which level Link is in, so a tracker can show the right map."""
        if self.slot is not None and self.quest_ready and self.level is not None:
            await self.send_msgs([{"cmd": "Set", "key": f"zelda_overture_level_{self.team}_{self.slot}", "default": 0,
                                   "want_reply": False, "operations": [{"operation": "replace", "value": self.level}]}])

    async def on_quest(self, message: str) -> None:
        cmd, *raw = message.split()
        nums = [int(n) for n in raw]
        if cmd == "HELLO":
            self.last_hello = (nums[0], nums[1])
            await self.greet_quest()
        elif cmd == "CHECK":
            self.quest_checks.add(nums[0])
            await self.flush_checks()
        elif cmd == "MAP":
            self.level = nums[0]
            await self.push_level()
        elif cmd == "GOAL" and self.quest_ready and not self.finished_game:
            self.finished_game = True
            await self.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}])

    async def quest_handler(self, socket: Any, *_: Any) -> None:
        if self.quest is not None:
            await self.quest.close()
        self.quest, self.quest_ready, self.quest_checks = socket, False, set()
        self.last_hello, self.warned_seed, self.level = None, False, None
        try:
            async for message in socket:
                try:
                    await self.on_quest(message)
                except (ValueError, IndexError):
                    logger.warning("Ignored a message from the quest: %r", message)
        except Exception as error:
            logger.debug("Quest connection ended: %s", error)
        finally:
            if self.quest is socket:
                self.quest, self.quest_ready = None, False
                logger.info("Quest disconnected. It will reconnect by itself.")

    def make_gui(self):
        ui = super().make_gui()
        ui.base_title = "Zelda: Overture Client"
        return ui


async def main(args: Any) -> None:
    import websockets
    ctx = OvertureContext(args.connect, args.password)
    ctx.auth = args.name
    try:
        quest_server = await websockets.serve(ctx.quest_handler, "127.0.0.1", PORT, ping_interval=None)
    except OSError:
        logger.error("Port %s is in use. Close any other Zelda: Overture client and try again.", PORT)
        quest_server = None
    ctx.server_task = asyncio.create_task(server_loop(ctx), name="server loop")
    if gui_enabled and not getattr(args, "nogui", False):
        ctx.run_gui()
    ctx.run_cli()
    logger.info("Waiting for Zelda: Overture AP to connect.")
    await ctx.exit_event.wait()
    if quest_server:
        quest_server.close()
    await ctx.shutdown()


def launch(*launch_args: str) -> None:
    Utils.init_logging("ZeldaOvertureClient", exception_logger="Client")
    logging.getLogger("websockets.server").setLevel(logging.WARNING)
    parser = get_base_parser(description="Zelda: Overture Archipelago client.")
    parser.add_argument("--name", default=None, help="Slot name to connect as.")
    parser.add_argument("url", nargs="?", help="Archipelago connection url")
    args = handle_url_arg(parser.parse_args(launch_args), parser=parser)
    asyncio.run(main(args))


if __name__ == "__main__":
    launch()
