
// ===================== Archipelago for Zelda: Overture =====================
// Talks to the Zelda: Overture Client on this computer. See the client for the message list.
const int AP_BLANK = 255;       // unused item: what Link picks up when the real contents belong to Archipelago
const int AP_MARK = 31;         // itemsprite Misc slot marking items that Archipelago is handing over
const int AP_ONETIME = 4;       // pickup flags set by the engine
const int AP_HOLDUP = 2;
const int AP_SHOPITEM = 16;
const int AP_ONETIME2 = 2048;
const int AP_FADE = 64;
const int AP_HALFMAGIC_SCREEN = 0x60;
const int AP_TEXT_FRAMES = 240;
const int AP_HOLD_FRAMES = 100;
const int AP_WANT_HOLD = 63;     // spare last slot of apText: 1 when a check was picked up without Link holding it up, 2 when he holds up the original item

// Saved with the game: 0 = items received, 1 = seed, 2 = Triforce pieces needed, 3 = half magic received, 4 = money caves are checks
int apSave[5];
bool apBought[256];             // shop items whose check has been bought
bool apSent[768];               // room checks sent since the last connection (map * 256 + screen * 2 + special)
char32 apText[64];
int apTextTimer;
websocket apWS;

bool apOpen() { return apWS && apWS->State == WEBSOCKET_STATE_OPEN; }
void apSend(char32[] s) { if (apOpen()) apWS->Send(s); }

// Reads the nth space-separated number of a message.
int apNum(char32[] m, int nth)
{
	int i = 0;
	for (int k = 0; k < nth; ++i) { unless (m[i]) return -1; if (m[i] == ' ') ++k; }
	int v = 0;
	for (; m[i] >= '0' && m[i] <= '9'; ++i) v = v * 10 + (m[i] - '0');
	return v;
}

// Always asks for the whole list of received items again: what Link already got is only checked, see apMissing().
void apHello() { char32 b[32]; sprintf(b, "HELLO %d 0", apSave[1]); apSend(b); }

// Gear Link was sent but does not have. Rupees, bombs, hearts, containers and potions can't be checked this way,
// and the Mushroom is gone once it has been traded.
bool apMissing(int id)
{
	switch (id)
	{
		case 1: case 2: case 3: case 9: case 28: case 29: case 30: case 48: case 58: case 86: case 87: return false;
		case 12: if (Hero->Item[90]) return false;
	}
	return id > 0 && id < 256 && !Hero->Item[id];
}
void apCheck(int code) { char32 b[32]; sprintf(b, "CHECK %d", code); apSend(b); }

// apSave[4]: 1 = money caves are checks, 2 = shops are not, 4 = cheap shop items are not, 8 = expensive ones are not, 16 = Zelda was reached
bool apShopCheck(int id)
{
	int off = 4;                    // the items over 255 rupees: Silver Arrow, Red Ring, Long Bow, Giant Quiver, Whisp Ring, Magic Bomb Bag, Whimsical Ring
	if (id == 14 || id == 18 || id == 68 || id == 76 || id == 99 || id == 106 || id == 122) off = 8;
	return !(apSave[4] & (2 | off));
}
// The client sends 0 = no shop checks, 1 = all, 2 = only the cheap items, 3 = only the expensive ones.
int apShopBits(int mode) { if (mode == 0) return 2; if (mode == 2) return 8; if (mode == 3) return 4; return 0; }

// Shops only sell checks. Everything else, and every check already bought, is taken off the counter.
// The potion shop is the exception: once its checks are bought (or when they are not checks) it sells ordinary potions.
void apClearShops()
{
	int shops[] = {0, 1, 2, 3, 5, 9, 10, 11, 12, 14, 16};           // not 4, the potion shop, or the "take one" caves
	for (int n = 0; n < 11; ++n)
	{
		shopdata shop = Game->LoadShopData(shops[n]);
		int k = 0;                      // what is left moves up: the game shows nothing at all when the first place is empty
		for (int i = 0; i < 3; ++i)
		{
			int id = shop->Item[i];
			if (id <= 0 || id == 9 || !apShopCheck(id) || apBought[id]) continue;     // 9: the any-level key is never a check
			int price = shop->Price[i];
			shop->Item[k] = id; shop->Price[k] = price; shop->HasItem[k] = true; ++k;
		}
		for (; k < 3; ++k) { shop->Item[k] = -1; shop->Price[k] = 0; shop->HasItem[k] = false; }
	}
}

// Every room keeps its own "item taken" flags, so checks made offline are never lost.
void apScanRooms()
{
	for (int m = 1; m <= 3; ++m)
		for (int s = 0; s < 0x80; ++s)
		{
			mapdata d = Game->LoadMapData(m, s);
			for (int k = 0; k < 2; ++k)
			{
				int slot = (m - 1) * 256 + s * 2 + k;
				if (apSent[slot] || !d->State[k ? ST_SPECIALITEM : ST_ITEM]) continue;
				apSent[slot] = true;
				// the Power Bracelet's Armos statue uses the "special" flag but is a normal room item
				int kind = (m == 1 && s == 0x24) ? 0 : k;
				apCheck(kind * 10000 + m * 1000 + s);
			}
		}
	for (int i = 0; i < 256; ++i) if (apBought[i]) apCheck(20000 + i);
}

// With money caves as checks, their rupees are in the item pool, so the caves themselves pay nothing.
void apEmptyMoneyCaves()
{
	int caves[] = {0x13, 0x28, 0x2D, 0x3D, 0x48, 0x4E, 0x51, 0x56, 0x5B, 0x62, 0x67, 0x6B, 0x71};
	for (int i = 0; i < 13; ++i) Game->LoadMapData(1, caves[i])->Catchall = 0;
}

void apResetSent() { for (int i = 0; i < 768; ++i) apSent[i] = false; }

void apGiveLevelItem(int code)
{
	int lv = Floor((code - 1000) / 10);
	switch ((code - 1000) % 10)
	{
		case 0: Game->LKeys[lv]++; break;
		case 1: Game->LItems[lv] |= LI_MAP; break;
		case 2: Game->LItems[lv] |= LI_COMPASS; break;
		case 3: Game->LItems[lv] |= LI_BOSSKEY; break;
		case 4: Game->LItems[lv] |= LI_TRIFORCE; break;
	}
	Audio->PlaySound(Game->LoadItemData(AP_BLANK)->PickupSound);
}

// Drops the item on Link, so counters, containers and equipping all work as usual.
// Received items skip heart requirements and pickup scripts: those belong to the place, not the item.
bool apGiveItem(int id)
{
	itemdata d = Game->LoadItemData(id);
	int hearts = d->MinHearts; int pscript = d->PScript;
	d->MinHearts = 0; d->PScript = 0;
	itemsprite it = Screen->CreateItem(id);
	it->Misc[AP_MARK] = 1;
	it->Pickup = 0;
	it->ForceGrab = true;
	bool taken = false;
	for (int f = 0; f < 180; ++f)
	{
		it->X = Hero->X; it->Y = Hero->Y;
		Waitframe();
		unless (it->isValid()) { taken = true; break; }
	}
	unless (taken) it->Remove();
	d->MinHearts = hearts; d->PScript = pscript;
	return taken && !apMissing(id);
}

int apTriforce() { int n = 0; for (int l = 1; l <= 8; ++l) if (Game->LItems[l] & LI_TRIFORCE) ++n; return n; }

// ----- Holding items up -----
bool apHolding() { return Hero->Action == LA_HOLD1LAND || Hero->Action == LA_HOLD2LAND || Hero->Action == LA_HOLD1WATER || Hero->Action == LA_HOLD2WATER; }

// The item to show for something received.
int apShownItem(int code)
{
	if (code >= 1000)
		switch ((code - 1000) % 10) { case 0: return 84; case 1: return 21; case 2: return 22; case 3: return 67; default: return 20; }
	if (code == 930) return 86;
	if (code == 900) return 41;
	return code;
}

// Only when Link is free to do it, so he never gets pulled off a raft or out of a fall. Returns true if he did.
bool apHoldUp(int id)
{
	switch (Hero->Action)
	{
		case LA_NONE: case LA_WALKING: case LA_ATTACKING: Hero->HeldItem = id; Hero->Action = id == 20 ? LA_HOLD2LAND : LA_HOLD1LAND; return true;
		case LA_SWIMMING: Hero->HeldItem = id; Hero->Action = LA_HOLD1WATER; return true;
	}
	return false;
}

// Adds the hearts needed to what the old man says, e.g. (8 HEARTS). The sword caves share one text, so each gets its own copy.
void apHeartTexts()
{
	int caves[] = {0x0A, 0x0F, 0x11, 0x21, 0x40, 0x6C};
	for (int i = 0; i < 6; ++i)
	{
		mapdata m = Game->LoadMapData(1, caves[i]);
		messagedata old = Game->LoadMessageData(m->String);
		char32 b[256]; old->Get(b);
		int n = strlen(b); while (n > 0 && b[n - 1] == ' ') --n;
		if (n == 0 || b[n - 1] == ')') continue;
		char32 h[16]; sprintf(h, "(%d HEARTS)", Game->LoadItemData(m->Catchall)->MinHearts);
		int len = strlen(h);
		if (n % 24 && n % 24 + 1 + len <= 24) b[n++] = ' ';
		else { while (n % 24) b[n++] = ' '; for (int k = Floor((24 - len) / 2); k > 0; --k) b[n++] = ' '; }
		for (int k = 0; k < len; ++k) b[n++] = h[k];
		b[n] = 0;
		if (caves[i] == 0x0A || caves[i] == 0x11)
		{
			messagedata c = Game->CreateMessage(); unless (c) continue;
			c->Next = old->Next; c->Tile = old->Tile; c->CSet = old->CSet; c->Font = old->Font; c->X = old->X; c->Y = old->Y;
			c->Width = old->Width; c->Height = old->Height; c->Sound = old->Sound; c->VSpace = old->VSpace; c->HSpace = old->HSpace;
			for (int k = 0; k < 8; ++k) c->Flags[k] = old->Flags[k];
			for (int k = 0; k < 4; ++k) c->Margins[k] = old->Margins[k];
			c->PortraitTile = old->PortraitTile; c->Transparent = old->Transparent; c->ShadowType = old->ShadowType; c->ShadowColor = old->ShadowColor;
			c->Set(b); m->String = c->ID;
		}
		else old->Set(b);
	}
}

bool apCanReceive() { return Hero->HP > 0 && !apHolding() && Hero->Action != LA_SCROLLING && Hero->Action != LA_FROZEN; }

// Swaps the contents of every check for a blank item. Runs whether or not the client is connected.
generic script AP_Pickup
{
	void run()
	{
		this->EventListen[GENSCR_EVENT_COLLECT_ITEM] = true;
		while (true)
		{
			WaitEvent();
			itemsprite it = Game->EventData[GENEV_ITEMCOL_ITEMPTR];
			if (it->Misc[AP_MARK] == 1) continue;
			int id = Game->EventData[GENEV_ITEMCOL_ID];
			int flags = Game->EventData[GENEV_ITEMCOL_PICKUP];
			// special item caves carry the shop flag too, so rule them out first
			if ((flags & AP_SHOPITEM) && !(flags & (AP_ONETIME | AP_ONETIME2)))
			{
				if (apBought[id] || !apShopCheck(id)) continue;     // an ordinary potion
				apBought[id] = true;
				apClearShops();
				Game->EventData[GENEV_ITEMCOL_ID] = AP_BLANK;
				apCheck(20000 + id);
			}
			else if (flags & (AP_ONETIME | AP_ONETIME2)) Game->EventData[GENEV_ITEMCOL_ID] = AP_BLANK;
			else continue;
			// Caves that offer a choice are one check: once Link takes one, the rest can only fade away.
			if (flags & AP_ONETIME2)
				for (int i = 1; i <= Screen->NumItems(); ++i)
				{
					itemsprite other = Screen->LoadItem(i);
					if (other != it && (other->Pickup & AP_ONETIME2)) other->Pickup = AP_DUMMY | AP_ONETIME | AP_FADE;
				}
			apText[AP_WANT_HOLD] = flags & AP_HOLDUP ? 2 : 1;
		}
	}
}

generic script AP_Client
{
	void run()
	{
		int retry = 0; bool greeted = false; bool ready = false; int scan = 0;
		int queue[0]; int retrySeed = 0;
		int holdTimer = 0; int shown = -1; int sentLevel = -1; apText[AP_WANT_HOLD] = 0;
		while (true)
		{
			// --- connection ---
			if (!apWS || apWS->State == WEBSOCKET_STATE_CLOSED)
			{
				greeted = false; ready = false; ResizeArray(queue, 0);
				if (retry-- <= 0) { apWS = new websocket("ws://127.0.0.1:17794"); retry = 180; }
			}
			else if (apOpen())
			{
				if (!greeted || (!ready && ++retrySeed >= 180)) { greeted = true; retrySeed = 0; apHello(); }
				while (apWS->HasMessage)
				{
					char32 m[] = apWS->Receive();
					if (m[0] == 'S')                    // SEED id triforce moneycaves
					{
						int seed = apNum(m, 1);
						if (apSave[1] == 0) { apSave[1] = seed; apSave[2] = apNum(m, 2); apSave[4] = (apNum(m, 3) > 0 ? 1 : 0) + apShopBits(apNum(m, 5));
							apClearShops(); apHello(); }
						else if (apSave[1] == seed && !ready) { ready = true; apResetSent(); scan = 0; }
					}
					else if (m[0] == 'I') { ArrayPushBack(queue, apNum(m, 1)); ArrayPushBack(queue, apNum(m, 2)); }
					else if (m[0] == 'D')               // DONE code: someone already collected this check
					{
						int code = apNum(m, 1);
						if (code >= 20000 && !apBought[code - 20000])
						{
							apBought[code - 20000] = true;
							apClearShops();
						}
					}
					else if (m[0] == 'T')               // TEXT message
					{
						int i = 0;
						for (; i < 62 && m[i + 5]; ++i) apText[i] = m[i + 5];
						apText[i] = 0; apTextTimer = AP_TEXT_FRAMES;
					}
				}
			}
			// --- Link holds up what he gets ---
			if (apText[AP_WANT_HOLD] == 1) { apText[AP_WANT_HOLD] = 0; if (apHoldUp(AP_BLANK)) holdTimer = AP_HOLD_FRAMES; }
			unless (apHolding()) holdTimer = 0;
			else if (holdTimer > 0 && --holdTimer == 0 && (Hero->Action == LA_HOLD1LAND || Hero->Action == LA_HOLD2LAND)) Hero->Action = LA_NONE;   // before the engine restarts the music
			// --- received items, one at a time ---
			bool few = SizeOfArray(queue) <= 6;         // catching up on many items: don't stop for each one
			if (SizeOfArray(queue) >= 2 && few && queue[0] == apSave[0] && shown != queue[0] && apHolding() && Hero->HeldItem == AP_BLANK)
			{
				// The check just picked up holds one of Link's own items: show it right away.
				shown = queue[0]; Hero->HeldItem = apShownItem(queue[1]); if (holdTimer > 0) holdTimer = AP_HOLD_FRAMES;
			}
			else if (SizeOfArray(queue) >= 2 && apCanReceive())
			{
				int idx = queue[0]; int code = queue[1];
				bool done = true; bool fresh = idx == apSave[0];
				if (idx == apSave[0])
				{
					if (code >= 1000) apGiveLevelItem(code);
					else if (code == 930) Game->DCounter[CR_RUPEES] += 30;
					else if (code == 900) { apSave[3] = 1; Game->Generic[GEN_MAGICDRAINRATE] = 1; }
					else done = apGiveItem(code);
					if (done) apSave[0]++;
				}
				else if (idx < apSave[0] && apMissing(code)) done = apGiveItem(code);   // sent before, but Link lost it
				if (done)
				{
					ArrayPopFront(queue); ArrayPopFront(queue);
					if (fresh && few && shown != idx && apHoldUp(apShownItem(code))) holdTimer = AP_HOLD_FRAMES;
					shown = -1;
				}
			}
			// --- checks and rules ---
			if (apSave[4] & 1) apEmptyMoneyCaves();
			if (--scan <= 0) { scan = 30; if (ready) apScanRooms(); }
			if (Game->LoadMapData(2, AP_HALFMAGIC_SCREEN)->State[ST_SPECIALITEM] && !apSave[3]) Game->Generic[GEN_MAGICDRAINRATE] = 2;
			if (apSave[1] && apTriforce() >= apSave[2]) { mapdata gate = Game->LoadMapData(3, 0x6E); gate->RoomType = 0; gate->Guy = 0; gate->String = 0; }
			if ((apSave[4] & 16) && ready && scan == 30) apSend("GOAL");     // Zelda was reached while the client was away
			unless (ready) sentLevel = -1;
			else if (Game->GetCurLevel() != sentLevel)      // lets a tracker follow Link from map to map
			{
				sentLevel = Game->GetCurLevel(); char32 b[16]; sprintf(b, "MAP %d", sentLevel); apSend(b);
			}
			if (apTextTimer > 0)
			{
				--apTextTimer;
				Screen->Rectangle(7, 0, 160, 255, 175, 0x0F, 1, 0, 0, 0, true, OP_OPAQUE);
				Screen->DrawString(7, 4, 164, FONT_Z3SMALL, 0x01, -1, TF_NORMAL, apText, OP_OPAQUE);
			}
			Waitframe();
		}
	}
}

// ----- The Archipelago icon -----
// The Archipelago logo is (c) 2022 by Krista Corkos and Christopher Wilson, licensed under
// Attribution-NonCommercial 4.0 International (http://creativecommons.org/licenses/by-nc/4.0/).
// Scaled down to one tile. It is drawn when the quest starts, so no tile in the quest file changes.
const int AP_TILE = 8480;       // an empty tile
const int AP_CSET = 12;         // an unused color set
const int AP_DUMMY = 8;

void apMakeIcon()
{
	int px[] = {0,0,0,0,0,0,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,1,12,12,12,12,1,0,0,0,0,0,0,0,0,1,1,1,12,12,12,12,1,1,1,0,0,0,0,1,1,3,2,1,12,12,12,12,1,4,4,1,1,0,1,3,2,2,2,2,1,12,12,1,4,4,4,4,5,1,1,3,2,2,2,2,2,12,12,5,4,4,4,4,5,1,1,3,2,1,1,2,3,1,1,5,4,1,1,5,5,1,0,1,1,14,14,1,1,0,0,1,1,10,10,1,1,0,1,14,13,14,14,13,1,0,0,1,10,10,10,10,11,1,1,14,14,14,14,14,1,1,1,1,11,10,11,11,11,1,1,14,14,14,14,1,7,7,7,8,1,11,11,11,11,1,0,1,14,13,1,8,7,9,9,7,8,1,10,10,1,0,0,0,1,13,1,8,7,9,9,7,9,1,10,1,0,0,0,0,0,1,1,9,7,9,9,7,9,1,1,0,0,0,0,0,0,0,0,1,9,8,8,9,1,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,0,0,0,0,0,0};
	for (int i = 0; i < 256; ++i) Graphics->SetTilePixel(AP_TILE, i % 16, (i - i % 16) / 16, px[i]);
	itemdata d = Game->LoadItemData(AP_BLANK);
	d->Tile = AP_TILE; d->CSet = AP_CSET; d->AFrames = 1; d->ASpeed = 0;
}

void apColorIcon()
{
	int r[] = {0,4,62,59,31,28,0,58,55,54,54,50,51,33,29,0}; int g[] = {0,4,60,57,51,49,0,43,40,40,39,37,29,35,32,0}; int b[] = {0,5,38,36,31,28,0,33,30,31,52,49,33,53,48,0};
	paldata p = Graphics->CreatePalData();
	for (int i = 0; i < 16; ++i) p->Color[AP_CSET * 16 + i] = Graphics->CreateRGB(r[i], g[i], b[i]);
	p->WriteMainCSet(AP_CSET);
	p->Free();
}

// Every check that has not been collected yet looks like the Archipelago icon.
generic script AP_Icons
{
	void run()
	{
		apMakeIcon();
		int timer = 0; int map = -1; int screen = -1;
		while (true)
		{
			WaitTo(SCR_TIMING_PRE_DRAW, true);
			// The engine has already chosen what Link holds up by the time a check is swapped in: correct it before it is drawn.
			if (apText[AP_WANT_HOLD] == 2) { apText[AP_WANT_HOLD] = 0; if (apHolding()) Hero->HeldItem = AP_BLANK; }
			if (--timer <= 0 || map != Game->GetCurDMap() || screen != Game->GetCurScreen())
			{
				timer = 60; map = Game->GetCurDMap(); screen = Game->GetCurScreen(); apColorIcon();
			}
			for (int i = 1; i <= Screen->NumItems(); ++i)
			{
				itemsprite it = Screen->LoadItem(i);
				if (it->Misc[AP_MARK]) continue;
				if (it->OriginalTile == AP_TILE)
				{
					// The game leaves a money cave's rupee lying there once it has paid out: clear it away.
					if ((it->Pickup & AP_DUMMY) && !(it->Pickup & AP_ONETIME)) { it->Remove(); --i; apText[AP_WANT_HOLD] = 1; Audio->PlaySound(Game->LoadItemData(AP_BLANK)->PickupSound); }
					continue;
				}
				bool check = false;
				if ((it->Pickup & AP_SHOPITEM) && !(it->Pickup & (AP_ONETIME | AP_ONETIME2))) check = apShopCheck(it->ID) && !apBought[it->ID];
				else if (it->Pickup & AP_DUMMY) check = (apSave[4] & 1) && (it->Pickup & AP_ONETIME);   // money caves
				else check = it->Pickup & (AP_ONETIME | AP_ONETIME2);
				unless (check) continue;
				it->OriginalTile = AP_TILE; it->Tile = AP_TILE; it->CSet = AP_CSET; it->FlashCSet = AP_CSET; it->NumFrames = 1; it->ASpeed = 0;
			}
			Waitframe();
		}
	}
}

// ----- Menu -----
// The quest links its menu slots by hand, for items found in the usual order, and the cursor cannot pass the
// display-only slots. So link the slots Link can equip from by what he owns instead. Left and right read like text: past
// the end of a row comes the next one. Up and down go to the next row that has something in it. Both wrap around.
bool apMenuSlot(subscreenwidget s)
{
	return s->Type == SUBWIDG_ITEMSLOT && s->GenFlags[SUBW_GENFL_SELECTABLE] && !s->Flags[1] && s->Y >= 0;   // flag 1: display only
}

void apFixMenu()
{
	subscreendata menu = Game->LoadASubData(0);
	unless (menu) return;
	subscreenpage page = menu->Pages[0];
	subscreenwidget all[0]; subscreenwidget owned[0];
	for (int i = 0; i < page->NumWidgets; ++i)
	{
		subscreenwidget s = page->Widgets[i];
		unless (apMenuSlot(s)) continue;
		ArrayPushBack(all, s);
		if (s->EquipItem > -1) ArrayPushBack(owned, s);
	}
	for (int i = 0; i < SizeOfArray(all); ++i)
	{
		subscreenwidget s = all[i];
		int to[4]; int best[4];
		for (int d = 0; d < 4; ++d) { to[d] = s->Pos; best[d] = 100000; }
		for (int k = 0; k < SizeOfArray(owned); ++k)
		{
			subscreenwidget o = owned[k];
			if (o == s) continue;
			int v[4];
			v[DIR_RIGHT] = (o->Pos - s->Pos + 256) % 256;       // the slots are numbered in reading order
			v[DIR_LEFT] = (s->Pos - o->Pos + 256) % 256;
			int dy = o->Y - s->Y; int side = Abs(o->X - s->X) / 32;
			if (Abs(dy) <= 6) { v[DIR_UP] = 100000; v[DIR_DOWN] = 100000; }
			else { v[DIR_DOWN] = ((dy + 256) % 256) * 8 + side; v[DIR_UP] = ((256 - dy) % 256) * 8 + side; }
			for (int d = 0; d < 4; ++d) if (v[d] < best[d]) { best[d] = v[d]; to[d] = o->Pos; }
		}
		for (int d = 0; d < 4; ++d) s->PosDirs[d] = to[d];
	}
}

// Nothing changes while the menu is open, so it is enough to keep the links up to date during play.
generic script AP_Menu
{
	void run()
	{
		int last = -1;
		while (true)
		{
			int now = 0; subscreendata menu = Game->LoadASubData(0);
			if (menu)
			{
				subscreenpage page = menu->Pages[0];
				for (int i = 0; i < page->NumWidgets; ++i)
					if (apMenuSlot(page->Widgets[i]) && page->Widgets[i]->EquipItem > -1) now = (now * 3 + i + 1) % 65521;
			}
			if (now != last) { last = now; apFixMenu(); }
			Waitframes(4);
		}
	}
}

void apStart()
{
	apHeartTexts();
	apClearShops();
	genericdata a = Game->LoadGenericData(Game->GetGenericScript("AP_Pickup")); unless (a->Running) a->Running = true;
	genericdata b = Game->LoadGenericData(Game->GetGenericScript("AP_Client")); unless (b->Running) b->Running = true;
	genericdata c = Game->LoadGenericData(Game->GetGenericScript("AP_Icons")); unless (c->Running) c->Running = true;
	genericdata d = Game->LoadGenericData(Game->GetGenericScript("AP_Menu")); unless (d->Running) d->Running = true;
}

// Runs when the game stops. Touching Zelda stops it with Link in his winning pose, right before the ending: that is the goal.
global script onExit
{
	void run() { if (Hero->Action == LA_WINNING) { apSave[4] |= 16; apSend("GOAL"); } }
}

// Runs when a save is loaded from the file menu. The shops are back to full stock by then, and "continueGame" only
// runs after Save and Continue or a Game Over.
global script onSaveLoad
{
	void run()
	{
		apStart();
	}
}
