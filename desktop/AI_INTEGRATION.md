# اتصال هوش مصنوعی نوس‌کرفت ۵

## تصمیم معماری

نوس‌کرفت ۵ قرار نیست به Minecraft Java Edition، Mineflayer یا سرور ماینکرفت وصل شود. عامل هوشمند باید به خود بازی NusCraft وصل شود.

این مخزن دو پیاده‌سازی بازی دارد:
- نسخه مرورگری JavaScript/Three.js در ریشه مخزن.
- نسخه دسکتاپ Python/Ursina در پوشه `desktop/`.

برای اتصال اولیه، نسخه دسکتاپ Python/Ursina هدف مناسب‌تری است، چون منطق بازی، بازیکن، جهان و سیستم بقا در همان فرایند Python در دسترس هستند. نسخه مرورگری بعداً می‌تواند یک آداپتور جداگانه داشته باشد؛ نباید فرض کنیم API یا ذخیره‌سازی دو نسخه یکسان است.

## اجزای پیشنهادی

```text
NUS AI (مدل/سیاست یادگیری)
        |
        v
NUSCraft 5 Agent
        |
        v
Game Bridge (قرارداد مشاهده و عمل)
        |
        v
NusCraft Python / Ursina
```

Bridge باید درون بازی Python اجرا شود و از همان توابع/اشیای بازی برای اعمال فرمان استفاده کند. در مرحله اول نیازی به کنترل موس و صفحه‌کلید از بیرون، OCR یا تشخیص تصویر نیست.

## قرارداد نسخه اول Bridge

### مشاهده (Observation)

- موقعیت و جهت بازیکن
- سرعت یا وضعیت حرکت و روی زمین بودن، در صورت دسترسی مطمئن از کنترلر
- سلامتی، گرسنگی و زره
- آیتم انتخاب‌شده و موجودی
- بلوک هدف‌گیری‌شده و چند بلوک نزدیک
- موجودات نزدیک و فاصله آن‌ها
- شناسه اسلات جهان و وضعیت زنده بودن بازیکن

### عمل (Action)

در فاز حرکت فقط:
- `noop`
- `move_forward`
- `move_backward`
- `turn_left`
- `turn_right`
- `jump`
- `stop`

هر عمل باید محدودیت زمانی/شدت داشته باشد و امکان توقف اضطراری وجود داشته باشد. بعد از عبور تست حرکت، عمل‌های mine/place و سپس تعامل با موجودات اضافه می‌شوند.

### تجربه و پاداش

هر گذار باید شامل observation قبل، action، observation بعد، رویدادهای رخ‌داده، reward و پایان اپیزود باشد. داده‌ها در پوشه داده محلی مخصوص عامل ذخیره شوند؛ نه در پوشه checkpointهای NUS AI.

## مراحل اجرا

1. **بررسی و آزمون محیط:** ساخت بازی و تست دستی اجرای بازی، کنترلر و world update.
2. **Bridge فقط-خواندنی:** ارسال observation بدون امکان تغییر جهان؛ تست دریافت موقعیت/سلامتی و قطع اتصال.
3. **کنترل حرکت محدود:** فعال‌کردن عمل‌های حرکت در یک جهان آزمایشی امن با توقف اضطراری.
4. **ثبت تجربه:** ذخیره transitionها و نمایش نتیجه هر اپیزود.
5. **یادگیری حرکت:** شروع با روش سبک و baseline تصادفی؛ اندازه‌گیری پیشرفت روی هدف‌های ساده.
6. **تعامل با جهان:** استخراج و گذاشتن بلوک، جمع‌آوری منابع، inventory و crafting.
7. **بقا و هدف‌گذاری:** گرسنگی، موجودات، پناهگاه و هدف‌های طولانی‌تر.

## مرزهای ایمنی و داده

- اتصال فقط به جهان محلی آزمایشی در شروع.
- Bridge به‌صورت پیش‌فرض فقط برای localhost در دسترس باشد؛ اگر TCP استفاده شد، bind روی `127.0.0.1` و اعتبارسنجی پیام‌ها الزامی است.
- هیچ دستوری نباید بتواند فایل دلخواه، shell یا کد Python اجرا کند.
- توقف اضطراری و قطع اتصال باید فوراً حرکت عامل را متوقف کند.
- فایل‌های مدل، داده‌های حجیم، رمزها و توکن‌ها commit نشوند.
- آموزش موجود NUS AI و checkpointهای آن تغییر نکنند.
- قابلیت‌هایی که هنوز پیاده‌سازی و آزمایش نشده‌اند در مستندات «برنامه‌ریزی‌شده» بمانند، نه «انجام‌شده».

## وضعیت فعلی

Launcher دسکتاپ امکان انتخاب پوشه AI را دارد، اما در حال حاضر فقط مسیر پوشه را در تنظیمات ذخیره می‌کند. هنوز مدل را بارگذاری نمی‌کند و فرمانی به بازیکن نمی‌دهد. اسکریپت `ai/train_brain.py` برای رفتار ساده موجودات بازی است و عامل یادگیرنده بازیکن محسوب نمی‌شود.

قبل از افزودن Bridge باید قراردادهای کنترلر Ursina و منطق update در `desktop/game.py` دقیقاً تست شوند. هر تغییر اجرایی باید همراه تست باشد.


## Implemented starter agent (2026-12)

The Python/Ursina runtime now includes `desktop/ai_agent.py`, a small tabular Q-learning controller. Press **N** to toggle this legacy player-control mode. Press **B** to spawn/pause the independent companion described below. It observes nearest hostile-creature distance/direction plus health and hunger; its bounded action set is forward, turn left/right, attack, jump, and wait. Rewards include distance progress, health changes, obstacle penalties, and successful hits. Its Q table is saved separately at `%APPDATA%/NusCraft5/nuscraft5_agent_q.json`.

This is an initial in-game learning prototype, not a completed autonomous survival/building agent and not a loader for the existing Persian NUS model. The selected AI folder in the launcher remains a path-only setting. The existing NUS model, training scripts, and checkpoints are not imported, copied, or modified. Unit tests cover the action whitelist, Q updates, persistence, and observation discretization.


## Independent companion prototype

`desktop/companion.py` adds a second Ursina actor, separate from the human-controlled player. Press **B** to spawn it next to the human player; press **B** again to pause/resume it. It has its own world position/body, a separate `Survival` instance, and a separate Q-table at `%APPDATA%/NusCraft5/nuscraft5_companion_q.json`. It follows the human when no hostile is close and uses its bounded learning policy to approach/attack nearby hostile creatures. This first companion milestone does not yet autonomously mine, place blocks, craft, or manage hostile aggro. The old player-takeover experiment remains on **N**.

## Startup and chunk-generation optimization

Chunk meshing now skips empty sky cells above the terrain/tree canopy instead of querying the full 64-block column, and block lookup only scans nearby tree origins in the narrow canopy band. This reduces redundant procedural terrain/tree queries during initial chunk creation and chunk rebuilds. No numeric speedup is claimed until measured on target Windows hardware. The existing world format and SQLite edits are unchanged.
