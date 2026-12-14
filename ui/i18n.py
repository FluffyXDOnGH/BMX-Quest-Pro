from PySide6.QtCore import (Qt)
from PySide6.QtWidgets import (QApplication)


from core.version import APP_NAME, APP_VERSION

STR, VERSION = {"ar": {}, "en": {}}, APP_VERSION


_FALLBACK = {
    "ar": {
        "accounts_title": "الحسابات", "pick_account": "اختار حساب للمتابعة",
        "add_account_opt": "إضافة حساب", "add_new_token": "إضافة توكن جديد",
        "paste_token": "الصق توكن الحساب هنا", "token_wrong_format": "شكل التوكن غير صحيح",
        "verifying": "جاري التحقق...", "token_invalid": "التوكن غير صالح",
        "error_prefix": "خطأ", "token_saved": "تم حفظ الحساب", "token_updated": "تم تحديث التوكن", "first_time": "أول مرة؟ ضيف حساب للبدء",
        "exit_short": "خروج", "loading_db": "جاري تحميل قاعدة البيانات...",
        "loading_accounts": "جاري تحميل الحسابات...", "proxy_none": "بدون بروكسي",
        "dashboard_title": "لوحة التحكم", "acc_name": "الاسم", "acc_uid": "المعرّف",
        "acc_token": "التوكن", "acc_proxy": "البروكسي", "acc_stats": "إحصائيات الكويستات",
        "stat_video": "فيديو", "stat_play": "ألعاب", "stat_ach": "إنجازات",
        "stats_loading": "جاري التحميل", "stats_fail": "فشل التحميل",
        "stats_token_invalid": "التوكن غير صالح", "ready": "جاهز",
        "run_title": "تشغيل الكويستات", "run_video": "كويستات الفيديو", "run_play": "كويستات الألعاب",
        "run_ach": "كويستات الإنجازات", "run_all": "تشغيل الكل", "use_proxy_q": "استخدم بروكسي",
        "no_proxy_avail": "مفيش بروكسي متاح", "running_with_proxy": "التشغيل ببروكسي",
        "running_direct": "تشغيل مباشر بدون بروكسي", "quest_running": "جاري التنفيذ",
        "done": "تم", "skipped": "تخطي", "failed": "فشل", "processed": "تمت معالجتها",
        "stopped": "تم الإيقاف", "running_failed": "فشل التشغيل",
        "phase_videos": "مرحلة الفيديو", "phase_games": "مرحلة الألعاب",
        "phase_ach": "مرحلة الإنجازات", "phase_done": "اكتملت المرحلة",
        "proxies_title": "البروكسيات", "p_total": "الإجمالي", "p_alive": "شغال",
        "p_dead": "ميت", "p_disabled": "معطّل", "p_assigned": "مستخدمين", "p_free": "فاضي",
        "p_check": "فحص", "p_prune": "تنظيف", "p_reload": "إعادة تحميل",
        "p_checking": "جاري الفحص...", "p_pruning": "جاري التنظيف...",
        "p_check_done": "سليم: {ok} • فاشل: {fail}",
        "p_prune_done": "تم حذف {removed} • إعادة توزيع {reassigned}",
        "p_orphaned": "{n} حساب بدون بروكسي", "p_reloaded": "تم تحميل {n} بروكسي",
        "p_enabled": "تم التفعيل", "lang_title": "اللغة", "lang_ar": "العربية", "lang_en": "English",
        "menu_run": "التشغيل", "menu_proxies": "البروكسيات", "menu_switch": "تبديل الحساب",
        "menu_exit": "خروج",
    },
    "en": {
        "accounts_title": "Accounts", "pick_account": "Pick an account to continue",
        "add_account_opt": "Add account", "add_new_token": "Add new token",
        "paste_token": "Paste the account token here", "token_wrong_format": "Invalid token format",
        "verifying": "Verifying...", "token_invalid": "Invalid token",
        "error_prefix": "Error", "token_saved": "Account saved", "token_updated": "Token updated", "first_time": "First time? Add an account to begin",
        "exit_short": "Exit", "loading_db": "Loading database...",
        "loading_accounts": "Loading accounts...", "proxy_none": "No proxy",
        "dashboard_title": "Dashboard", "acc_name": "Name", "acc_uid": "User ID",
        "acc_token": "Token", "acc_proxy": "Proxy", "acc_stats": "Quest stats",
        "stat_video": "Video", "stat_play": "Games", "stat_ach": "Achievements",
        "stats_loading": "Loading", "stats_fail": "Failed to load",
        "stats_token_invalid": "Token invalid", "ready": "Ready",
        "run_title": "Run quests", "run_video": "Video quests", "run_play": "Play quests",
        "run_ach": "Achievement quests", "run_all": "Run all", "use_proxy_q": "Use proxy",
        "no_proxy_avail": "No proxy available", "running_with_proxy": "Running with proxy",
        "running_direct": "Running direct without proxy", "quest_running": "Running",
        "done": "Done", "skipped": "Skipped", "failed": "Failed", "processed": "processed",
        "stopped": "Stopped", "running_failed": "Run failed",
        "phase_videos": "Video phase", "phase_games": "Games phase",
        "phase_ach": "Achievements phase", "phase_done": "Phase complete",
        "proxies_title": "Proxies", "p_total": "Total", "p_alive": "Alive",
        "p_dead": "Dead", "p_disabled": "Disabled", "p_assigned": "Assigned", "p_free": "Free",
        "p_check": "Check", "p_prune": "Prune", "p_reload": "Reload",
        "p_checking": "Checking...", "p_pruning": "Pruning...",
        "p_check_done": "OK: {ok} • Failed: {fail}",
        "p_prune_done": "Removed {removed} • Reassigned {reassigned}",
        "p_orphaned": "{n} accounts without proxy", "p_reloaded": "Loaded {n} proxies",
        "p_enabled": "Enabled", "lang_title": "Language", "lang_ar": "العربية", "lang_en": "English",
        "menu_run": "Run", "menu_proxies": "Proxies", "menu_switch": "Switch account",
        "menu_exit": "Exit",
    },
}


for _c in ("ar", "en"):
    STR[_c].update(_FALLBACK[_c])


EXTRA = {
    "ar": {
        "nav_dashboard": "الرئيسية",
        "nav_settings": "الإعدادات",
        "refresh": "تحديث",
        "run_start": "ابدأ التشغيل",
        "run_stop": "إيقاف",
        "stopping": "جاري الإيقاف...",
        "idle": "في وضع الاستعداد",
        "log_title": "سجل النشاط",
        "task_title": "المهمة",
        "paste_hint": "الصق التوكن هنا",
        "cancel": "إلغاء",
        "verify_btn": "تحقق وحفظ",
        "overall": "التقدم الكلي",
        "enable_selected": "تشغيل المحدد",
        "about": "حول البرنامج",
        "about_text": "برنامج انهاء الكويستات تلقائيا",
        "select_row": "اختار بروكسي من الجدول الأول",
        "run_finished": "انتهى التشغيل",
        "boot_failed": "فشل بدء التشغيل",
        "phase_delay": "استراحة {s}ث قبل المرحلة التالية",
        "undecryptable": "{n} حساب مش قادر يتفك تشفيره (المفتاح اتغيّر) — ضيف التوكن تاني",
        "p_none_disabled": "مفيش بروكسيات معطّلة",
        "token_rate_limited": "ديسكورد رفض مؤقتاً (Rate limit) — جرّب بعد دقيقة",
        "token_forbidden": "ديسكورد حظر الطلب (403) — جرّب بروكسي/VPN أو الحساب مقفول",
        "token_duplicate": "الحساب ده موجود بالفعل",
        "token_net_error": "تعذّر الاتصال بديسكورد",
        "loading": "جاري التحميل...",
    },
    "en": {
        "nav_dashboard": "Dashboard",
        "nav_settings": "Settings",
        "refresh": "Refresh",
        "run_start": "Start run",
        "run_stop": "Stop",
        "stopping": "Stopping...",
        "idle": "Standing by",
        "log_title": "Activity log",
        "task_title": "Task",
        "paste_hint": "Paste token here",
        "cancel": "Cancel",
        "verify_btn": "Verify & save",
        "overall": "Overall progress",
        "enable_selected": "Enable selected",
        "about": "About",
        "about_text": "A program running quests automatically",
        "select_row": "Select a proxy row first",
        "run_finished": "Run finished",
        "boot_failed": "Startup failed",
        "phase_delay": "Cooling down {s}s before next phase",
        "undecryptable": "{n} account(s) could not be decrypted (key changed) — add the token again",
        "p_none_disabled": "No disabled proxies",
        "token_rate_limited": "Discord rate-limited the request — try again in a minute",
        "token_forbidden": "Discord blocked the request (403) — try a proxy/VPN, or the account is locked",
        "token_duplicate": "This account already exists",
        "token_net_error": "Could not reach Discord",
        "loading": "Loading...",
    },
}


for _code, _d in EXTRA.items():
    STR[_code].update(_d)


EXTRA2 = {
    "ar": {
        "err_401": "التوكن ده مش صالح أو انتهت صلاحيته — ضيفه من جديد",
        "err_403": "ديسكورد منع الطلب — جرّب بروكسي أو VPN، وممكن يكون الحساب مقيّد",
        "err_404": "الكويست مش موجود دلوقتي — حدّث القائمة",
        "err_429": "ديسكورد طلب منك تهدّى شوية — استنى دقيقة وجرّب تاني",
        "err_5xx": "سيرفرات ديسكورد مشغولة دلوقتي — جرّب بعد شوية",
        "err_network": "مفيش اتصال بديسكورد — اتأكد من النت أو البروكسي",
        "err_timeout": "الاتصال أخد وقت طويل — جرّب تاني أو غيّر البروكسي",
        "err_gateway": "مقدرناش نتصل بخدمة الألعاب — اتأكد من النت أو البروكسي وجرّب تاني",
        "err_unknown": "حصلت مشكلة غير متوقعة — جرّب تاني",
        "info_no_quests": "مفيش كويستات مناسبة للتشغيل دلوقتي",
        "nav_library": "المكتبة",
        "lib_title": "مكتبة الكويستات",
        "lib_search": "ابحث باسم الكويست أو اللعبة...",
        "f_all": "الكل", "f_video": "فيديو", "f_play": "ألعاب", "f_ach": "إنجازات",
        "f_ready": "جاهز للتشغيل", "f_done": "مكتمل", "f_expired": "منتهي",
        "st_available": "متاح", "st_enrolled": "شغّال", "st_completed": "مكتمل", "st_expired": "منتهي",
        "lib_select_all": "تحديد المتاح", "lib_clear": "إلغاء التحديد",
        "lib_run_selected": "تشغيل المحدد",
        "lib_selected_n": "{n} محدد", "lib_count_n": "{n} كويست",
        "lib_empty": "مفيش كويستات على الحساب ده دلوقتي",
        "lib_none_match": "مفيش نتائج بالفلتر ده",
        "lib_loading": "جاري تحميل الكويستات...",
        "lib_reward": "الجائزة", "lib_unsupported": "نوع غير مدعوم في البرنامج",
        "lib_pick_first": "حدّد كويست واحد على الأقل",
        "min_n": "{n} دقيقة", "sec_n": "{n} ثانية",
        "left_days": "باقي {n} يوم", "left_hours": "باقي {n} ساعة", "left_soon": "ينتهي قريب",
        "lib_updated": "تم تحديث القائمة",
        "run_sel_info": "كويستات محددة من المكتبة: {n}",
        "run_sel_btn": "تشغيل المحدد",
        "run_clear_sel": "رجوع للتشغيل العادي",
        "elapsed": "الوقت",
        "p_add": "إضافة", "p_add_title": "إضافة بروكسيات",
        "p_add_hint": "اكتب أو الصق بروكسي (واحد في كل سطر) أو استورد ملف نصي",
        "p_add_formats": "الصيغ: host:port • user:pass@host:port • host:port:user:pass • http://...",
        "p_import_file": "استيراد ملف", "p_pick_file": "اختار ملف بروكسيات",
        "p_paste_ph": "مثال:\n185.10.20.30:8080\nuser:pass@45.1.2.3:3128",
        "p_summary": "سليم: {ok} • مكرر: {dup} • موجود: {have} • غير صالح: {bad}",
        "p_socks_n": "{n} بروكسي SOCKS مش مدعوم هنا (HTTP/HTTPS بس)",
        "p_added": "تمت إضافة {n} بروكسي ورُتّبت القائمة",
        "p_none_new": "مفيش بروكسيات جديدة للإضافة",
        "p_test_after": "افحصهم بعد الإضافة",
        "p_file_error": "مقدرناش نقرا الملف ده",
        "p_delete": "حذف", "p_disable": "تعطيل", "p_enable": "تفعيل",
        "p_deleted": "تم حذف البروكسي", "p_disabled_ok": "تم تعطيل البروكسي",
        "p_confirm_del": "اضغط حذف تاني للتأكيد",
        "p_col_status": "الحالة", "p_col_type": "النوع", "p_col_user": "مستخدم",
        "p_s_alive": "شغال", "p_s_dead": "ميت", "p_s_disabled": "معطّل", "p_s_used": "مستخدم",
        "p_none_all": "مفيش بروكسيات لسه — ضيف أول بروكسي",
        "p_why_format": "صيغة غير مفهومة", "p_why_host": "عنوان غير صحيح",
        "p_why_port": "بورت غير صحيح", "p_why_scheme": "نوع غير معروف",
        "p_first_bad": "أول خطأ: {why} — «{line}»",
        "close": "إغلاق",
    },
    "en": {
        "err_401": "This token is invalid or has expired — add it again",
        "err_403": "Discord blocked the request — try a proxy or VPN; the account may be restricted",
        "err_404": "That quest no longer exists — refresh the list",
        "err_429": "Discord asked us to slow down — wait a minute and try again",
        "err_5xx": "Discord's servers are busy right now — try again shortly",
        "err_network": "Can't reach Discord — check your internet or proxy",
        "err_timeout": "The connection took too long — try again or switch proxy",
        "err_gateway": "Couldn't connect to the games service — check your internet or proxy and retry",
        "err_unknown": "Something unexpected happened — please try again",
        "info_no_quests": "No suitable quests to run right now",
        "nav_library": "Library",
        "lib_title": "Quest library",
        "lib_search": "Search by quest or game name...",
        "f_all": "All", "f_video": "Video", "f_play": "Games", "f_ach": "Achievements",
        "f_ready": "Ready to run", "f_done": "Completed", "f_expired": "Expired",
        "st_available": "Available", "st_enrolled": "Running", "st_completed": "Completed", "st_expired": "Expired",
        "lib_select_all": "Select available", "lib_clear": "Clear selection",
        "lib_run_selected": "Run selected",
        "lib_selected_n": "{n} selected", "lib_count_n": "{n} quests",
        "lib_empty": "No quests on this account right now",
        "lib_none_match": "No results for this filter",
        "lib_loading": "Loading quests...",
        "lib_reward": "Reward", "lib_unsupported": "Type not supported by this app",
        "lib_pick_first": "Select at least one quest",
        "min_n": "{n} min", "sec_n": "{n} s",
        "left_days": "{n} d left", "left_hours": "{n} h left", "left_soon": "Ending soon",
        "lib_updated": "List updated",
        "run_sel_info": "Selected from library: {n}",
        "run_sel_btn": "Run selected",
        "run_clear_sel": "Back to normal run",
        "elapsed": "Elapsed",
        "p_add": "Add", "p_add_title": "Add proxies",
        "p_add_hint": "Type or paste proxies (one per line) or import a text file",
        "p_add_formats": "Formats: host:port • user:pass@host:port • host:port:user:pass • http://...",
        "p_import_file": "Import file", "p_pick_file": "Choose a proxy file",
        "p_paste_ph": "Example:\n185.10.20.30:8080\nuser:pass@45.1.2.3:3128",
        "p_summary": "Valid: {ok} • Duplicates: {dup} • Already added: {have} • Invalid: {bad}",
        "p_socks_n": "{n} SOCKS prox(ies) not supported here (HTTP/HTTPS only)",
        "p_added": "Added {n} prox(ies) and sorted the list",
        "p_none_new": "No new proxies to add",
        "p_test_after": "Test them after adding",
        "p_file_error": "Couldn't read that file",
        "p_delete": "Delete", "p_disable": "Disable", "p_enable": "Enable",
        "p_deleted": "Proxy deleted", "p_disabled_ok": "Proxy disabled",
        "p_confirm_del": "Press Delete again to confirm",
        "p_col_status": "Status", "p_col_type": "Type", "p_col_user": "In use",
        "p_s_alive": "Alive", "p_s_dead": "Dead", "p_s_disabled": "Disabled", "p_s_used": "In use",
        "p_none_all": "No proxies yet — add your first one",
        "p_why_format": "Unrecognised format", "p_why_host": "Invalid address",
        "p_why_port": "Invalid port", "p_why_scheme": "Unknown type",
        "p_first_bad": "First issue: {why} — \u201c{line}\u201d",
        "close": "Close",
    },
}
for _code, _d in EXTRA2.items():
    STR[_code].update(_d)


EXTRA3 = {
    "ar": {
        "lib_age_now": "اتحدّثت الآن",
        "lib_age_min": "آخر تحديث: منذ {n} د",
        "lib_age_hr": "آخر تحديث: منذ {n} س",
        "lib_fresh": "البيانات حديثة ({ago}) — محفوظة محلياً لتجنب الحظر المؤقت",
        "lib_showing_saved": "بنعرض آخر نسخة محفوظة",
        "lib_cache_tip": "البيانات محفوظة محلياً ومابتتجددش من ديسكورد غير لما تقدم",
        "stats_cached": "الأرقام حديثة بالفعل (من النسخة المحفوظة)",
    },
    "en": {
        "lib_age_now": "Updated just now",
        "lib_age_min": "Updated {n} min ago",
        "lib_age_hr": "Updated {n} h ago",
        "lib_fresh": "Data is fresh ({ago}) — stored locally to avoid rate limits",
        "lib_showing_saved": "showing the last saved copy",
        "lib_cache_tip": "Data is stored locally and only re-fetched from Discord when it gets old",
        "stats_cached": "Numbers are already up to date (from the saved copy)",
    },
}
for _code, _d in EXTRA3.items():
    STR[_code].update(_d)


EXTRA4 = {
    "ar": {
        "nav_quests": "الكويستات", "run_title": "الكويستات",
        "q_fetch": "جلب الكويستات", "q_pct": "نسبة الاكتمال",
        "q_total": "الإجمالي", "q_completed": "مكتمل", "q_ready": "جاهز للتشغيل",
        "q_running": "شغّال", "q_expired": "منتهي", "q_unsup": "غير مدعوم",
        "q_avail_yes": "متاح {n} كويست للتشغيل", "q_avail_no": "مفيش كويستات متاحة للتشغيل دلوقتي",
        "q_not_fetched": "لسه ماتجلبتش كويستات الحساب ده — اضغط «جلب الكويستات»",
        "q_run_sel": "تشغيل المحدد", "q_run_all": "تشغيل كل المتاح",
        "q_use_proxy": "بروكسي", "q_pick_hint": "اضغط على أي كويست لتحديده وعرض تفاصيله",
        "q_details": "تفاصيل الكويست", "q_none_run": "مفيش كويستات قابلة للتشغيل هنا",
        "q_sel_n": "{n} محدد", "q_sec_hint": "{n} كويست",
        "d_game": "اللعبة", "d_publisher": "الناشر", "d_type": "النوع", "d_duration": "المدة المطلوبة",
        "d_progress": "التقدّم", "d_state": "الحالة", "d_reward": "الجائزة", "d_expires": "ينتهي في",
        "d_starts": "بدأ في", "d_enrolled": "اشتركت في", "d_completed": "اكتمل في", "d_id": "المعرّف",
        "d_left": "المتبقي",
        "ty_WATCH_VIDEO": "مشاهدة فيديو", "ty_WATCH_VIDEO_ON_MOBILE": "فيديو (موبايل)",
        "ty_PLAY_ON_DESKTOP": "لعب على الكمبيوتر", "ty_ACHIEVEMENT_IN_ACTIVITY": "إنجاز داخل نشاط",
        "ty_STREAM_ON_DESKTOP": "بث", "ty_PLAY_ON_XBOX": "إكسبوكس", "ty_PLAY_ON_PLAYSTATION": "بلايستيشن",
        "ty_PLAY_ACTIVITY": "نشاط",
        "lr_title": "آخر تشغيل", "lr_none": "لسه ماتشغّلش حاجة",
        "lr_when": "{when} • استغرق {dur}", "lr_pct": "الاكتمال: {a}% ← {b}%",
        "lr_stopped": "اتوقّف يدوياً", "lr_errors": "أخطاء: {n}",
        "tk_fetch_title": "جلب الكويستات", "tk_run_title": "تشغيل الكويستات",
        "st_connect": "جاري الاتصال بديسكورد...", "st_received": "وصل الرد — جاري تحليل الكويستات...",
        "st_saving": "جاري الحفظ في الكاش المحلي...", "st_cache": "البيانات حديثة — اتقرت من الكاش المحلي",
        "st_updating": "جاري تحديث النسب...", "st_starting": "جاري التجهيز...",
        "tk_now": "يجري الآن", "tk_processed": "{a} / {b} تمت معالجتها",
        "tk_close": "إغلاق", "tk_retry": "إعادة المحاولة", "tk_errors": "الأخطاء",
        "tk_no_errors": "مفيش أخطاء", "tk_ok": "اكتمل", "tk_stopped": "اتوقّف", "tk_failed": "فشل",
        "tk_fetch_done": "تم جلب {n} كويست",
        "tk_breakdown": "فيديو {v} • ألعاب {p} • إنجازات {a} • جاهز للتشغيل {r}",
        "tk_busy": "في مهمة شغالة — أوقفها الأول", "tk_log": "السجل", "tk_took": "المدة",
        "tk_result_line": "{name} — {res}", "tk_pct_final": "النسبة الفعلية: {a}% ← {b}%",
        "tk_selected": "{n} كويست مطلوب",
    },
    "en": {
        "nav_quests": "Quests", "run_title": "Quests",
        "q_fetch": "Fetch quests", "q_pct": "Completion",
        "q_total": "Total", "q_completed": "Completed", "q_ready": "Ready to run",
        "q_running": "Running", "q_expired": "Expired", "q_unsup": "Unsupported",
        "q_avail_yes": "{n} quest(s) available to run", "q_avail_no": "No quests available to run right now",
        "q_not_fetched": "Quests for this account haven't been fetched yet — press “Fetch quests”",
        "q_run_sel": "Run selected", "q_run_all": "Run all available",
        "q_use_proxy": "Proxy", "q_pick_hint": "Click a quest to select it and see its details",
        "q_details": "Quest details", "q_none_run": "No runnable quests here",
        "q_sel_n": "{n} selected", "q_sec_hint": "{n} quests",
        "d_game": "Game", "d_publisher": "Publisher", "d_type": "Type", "d_duration": "Required time",
        "d_progress": "Progress", "d_state": "Status", "d_reward": "Reward", "d_expires": "Expires",
        "d_starts": "Started", "d_enrolled": "Enrolled", "d_completed": "Completed", "d_id": "ID",
        "d_left": "Time left",
        "ty_WATCH_VIDEO": "Watch video", "ty_WATCH_VIDEO_ON_MOBILE": "Video (mobile)",
        "ty_PLAY_ON_DESKTOP": "Play on desktop", "ty_ACHIEVEMENT_IN_ACTIVITY": "Activity achievement",
        "ty_STREAM_ON_DESKTOP": "Stream", "ty_PLAY_ON_XBOX": "Xbox", "ty_PLAY_ON_PLAYSTATION": "PlayStation",
        "ty_PLAY_ACTIVITY": "Activity",
        "lr_title": "Last run", "lr_none": "Nothing has been run yet",
        "lr_when": "{when} • took {dur}", "lr_pct": "Completion: {a}% → {b}%",
        "lr_stopped": "Stopped manually", "lr_errors": "Errors: {n}",
        "tk_fetch_title": "Fetching quests", "tk_run_title": "Running quests",
        "st_connect": "Connecting to Discord...", "st_received": "Response received — parsing quests...",
        "st_saving": "Saving to the local cache...", "st_cache": "Data is fresh — read from the local cache",
        "st_updating": "Updating percentages...", "st_starting": "Getting ready...",
        "tk_now": "Now running", "tk_processed": "{a} / {b} processed",
        "tk_close": "Close", "tk_retry": "Try again", "tk_errors": "Errors",
        "tk_no_errors": "No errors", "tk_ok": "Finished", "tk_stopped": "Stopped", "tk_failed": "Failed",
        "tk_fetch_done": "Fetched {n} quest(s)",
        "tk_breakdown": "Video {v} • Games {p} • Achievements {a} • Ready {r}",
        "tk_busy": "A task is running — stop it first", "tk_log": "Log", "tk_took": "Duration",
        "tk_result_line": "{name} — {res}", "tk_pct_final": "Actual completion: {a}% → {b}%",
        "tk_selected": "{n} quest(s) requested",
    },
}
for _code, _d in EXTRA4.items():
    STR[_code].update(_d)


EXTRA5 = {
    "ar": {
        "nav_about": "حول المطوّر", "about_dev": "مطوّر الأداة", "about_role": "مطوّر ومصمّم الأداة",
        "about_links": "تواصل معي", "link_missing": "لسه مش مضاف",
        "link_missing_tip": "رابط {name} مش متاح",
        "link_open_failed": "ماقدرتش أفتح الرابط",
    },
    "en": {
        "nav_about": "About", "about_dev": "Developer", "about_role": "Developer & designer of this tool",
        "about_links": "Get in touch", "link_missing": "Not added yet",
        "link_missing_tip": "{name} link is not available",
        "link_open_failed": "Couldn't open the link",
    },
}
for _code, _d in EXTRA5.items():
    STR[_code].update(_d)


EXTRA6 = {
    "ar": {
        "del_account": "حذف الحساب",
        "del_title": "حذف الحساب؟",
        "del_body": "هيتم حذف «{name}» من البرنامج مع التوكن والكاش وآخر تشغيل وصورته. الحساب على ديسكورد نفسه مش هيتأثر.",
        "del_confirm": "احذف",
        "del_done": "تم حذف الحساب",
        "profile_updated": "تم تحديث بيانات الحساب",
    },
    "en": {
        "del_account": "Delete account",
        "del_title": "Delete this account?",
        "del_body": "\u201c{name}\u201d will be removed from this app along with its token, cache, last run and avatar. Your Discord account itself is not affected.",
        "del_confirm": "Delete",
        "del_done": "Account deleted",
        "profile_updated": "Account info updated",
    },
}
for _code, _d in EXTRA6.items():
    STR[_code].update(_d)


EXTRA7 = {
    "ar": {
        "upd_title": "تحديث البرنامج", "upd_current": "الإصدار الحالي", "upd_check": "فحص التحديث",
        "upd_checking": "جاري الفحص...", "upd_uptodate": "إنت على آخر إصدار ✓",
        "upd_found": "فيه إصدار جديد: {v}", "upd_install": "تحديث الآن",
        "upd_available": "فيه تحديث جديد", "upd_versions": "الإصدار الحالي {cur}  ←  الجديد {new}",
        "upd_notes": "جديد الإصدار", "upd_no_notes": "مفيش ملاحظات لهذا الإصدار.",
        "upd_later": "لاحقًا", "upd_now": "تحديث الآن", "upd_retry": "إعادة المحاولة",
        "upd_downloading": "جاري التنزيل... {p}%", "upd_launching": "تم التجهيز — البرنامج هيتقفل ويتثبّت التحديث تلقائيًا وبعدها يفتح تاني...", "upd_extracting": "جاري التحقق من الملف... {p}%",
        "upd_failed": "فشل التحديث", "upd_failed_check": "تعذّر فحص التحديث",
        "upd_err_network": "مشكلة في الاتصال بالإنترنت", "upd_err_rate": "GitHub رفض الطلب مؤقتًا، جرّب بعد شوية",
        "upd_err_http": "رد غير متوقع من GitHub", "upd_err_bad": "بيانات الإصدار غير صالحة",
        "upd_err_noasset": "الإصدار مفيهوش ملف التحديث (.exe)", "upd_err_pkg": "الملف المنزّل مش ملف تثبيت صالح", "upd_err_size": "الملف المنزّل ناقص",
        "upd_err_hash": "فشل التحقق من سلامة الملف (SHA-256)", "upd_err_cancelled": "تم الإلغاء",
        "upd_err_io": "مش قادر أكتب الملف على الجهاز", "upd_err_unknown": "خطأ غير متوقع",
        "upd_pause": "إيقاف مؤقت", "upd_resume": "استئناف", "upd_paused": "متوقف مؤقتًا... {p}%",
        "upd_reconnecting": "الاتصال ضعيف أو مقطوع - بيعيد الاتصال تلقائيًا...", "upd_connecting": "جاري الاتصال...",
        "upd_verifying": "جاري التحقق من الملف... {p}%", "upd_eta": "المتبقي {eta}",
        "nav_hype": "الهايب سكواد", "nav_fake": "اللعب المزيف", "fg_show_win": "إظهار النافذة", "fg_show_tip": "النافذة بتفتح ظاهرة بدل ما تتحط برّه الشاشة", "fg_win_hint": "بتفتح نافذة حقيقية باسم اللعبة (برّه الشاشة افتراضيًا) وديسكورد ديسكتوب بيكتشفها. محتاج ويندوز.", "fg_no_csc": "مش لاقي csc.exe (.NET Framework) على الجهاز", "fg_stub_fail": "فشل تجهيز ملف النافذة", "fg_preparing": "جاري التجهيز...",  "fg_no_exe": "اللعبة دي مالهاش ملف ويندوز — شيلها من القايمة", "fg_need_windows": "وضع اللعب المزيف بيشتغل على ويندوز بس",  "fg_title": "وضع اللعب المزيف", "fg_idle": "متوقف", "fg_sync": "تحديث الألعاب", "fg_catalog": "ألعاب ديسكورد", "fg_search": "ابحث عن لعبة...", "fg_minutes": "المدة (دقيقة)", "fg_open": "مفتوح", "fg_open_tip": "يفضل شغال لحد ما توقفه (لازم يكون آخر لعبة في القايمة)", "fg_add": "إضافة للقايمة", "fg_queue": "قايمة التشغيل", "fg_queue_hint": "الألعاب بتشتغل بالترتيب، كل واحدة بوقتها. دوس مرتين على الوقت لتعديله.", "fg_col_game": "اللعبة", "fg_col_time": "المدة", "fg_remove": "حذف", "fg_clear": "مسح الكل", "fg_loop": "تكرار القايمة", "fg_loop_tip": "لما القايمة تخلص ترجع من الأول (مش بيشتغل لو آخر لعبة مفتوحة)", "fg_nothing": "مفيش لعبة شغالة", "fg_start": "ابدأ", "fg_stop": "إيقاف", "fg_syncing": "جاري تحديث الألعاب...", "fg_sync_fail": "تعذّر تحديث الألعاب", "fg_sync_ok": "تم تحديث الألعاب: {n} لعبة", "fg_need_time": "اكتب مدة بالدقايق أو فعّل «مفتوح»", "fg_min": "د", "fg_open_last": "اللعبة المفتوحة لازم تكون آخر لعبة في القايمة", "fg_connecting": "جاري الاتصال...", "fg_running": "شغّال", "fg_reconnecting": "إعادة اتصال...", "fg_stopping": "جاري الإيقاف...", "fg_failed": "فشل التشغيل", "fg_finished": "خلصت القايمة", "fg_playing": "بتلعب الآن: {name}",  "hs_page_title": "شارة HypeSquad", "hs_title": "HypeSquad", "hs_checking": "جاري الفحص...", "hs_unavailable": "تعذّر الفحص",
        "hs_hint": "شارة HypeSquad بتظهر على بروفايلك في ديسكورد. اختار البيت اللي عايزه وبعدها دوس تطبيق.",
        "hs_bravery": "Bravery - الشجاعة", "hs_brilliance": "Brilliance - التألق", "hs_balance": "Balance - التوازن",
        "hs_current": "الحالية", "hs_has": "الشارة الحالية: {name}", "hs_none": "مفيش شارة HypeSquad على الحساب",
        "hs_pick": "اختار بيت من الثلاثة لتغيير الشارة", "hs_same": "ده البيت الحالي بالفعل",
        "hs_change_to": "هيتغيّر البيت إلى {name}", "hs_apply": "تطبيق الشارة", "hs_applying": "جاري التطبيق...",
        "hs_done": "تم تغيير الشارة إلى {name}", "hs_err_rejected": "ديسكورد رفض تغيير الشارة — جرّب تاني بعد شوية",
},
    "en": {
        "upd_title": "Software update", "upd_current": "Current version", "upd_check": "Check for updates",
        "upd_checking": "Checking...", "upd_uptodate": "You're on the latest version ✓",
        "upd_found": "New version available: {v}", "upd_install": "Update now",
        "upd_available": "A new update is available", "upd_versions": "Current {cur}  →  New {new}",
        "upd_notes": "What's new", "upd_no_notes": "No release notes for this version.",
        "upd_later": "Later", "upd_now": "Update now", "upd_retry": "Retry",
        "upd_downloading": "Downloading... {p}%", "upd_launching": "Ready — the app will close, install the update automatically and reopen...", "upd_extracting": "Verifying file... {p}%",
        "upd_failed": "Update failed", "upd_failed_check": "Couldn't check for updates",
        "upd_err_network": "Internet connection problem", "upd_err_rate": "GitHub rate-limited the request, try again later",
        "upd_err_http": "Unexpected response from GitHub", "upd_err_bad": "Invalid release data",
        "upd_err_noasset": "The release has no installer (.exe)", "upd_err_pkg": "The downloaded file is not a valid installer", "upd_err_size": "Downloaded file is incomplete",
        "upd_err_hash": "File integrity check failed (SHA-256)", "upd_err_cancelled": "Cancelled",
        "upd_err_io": "Can't write the file to disk", "upd_err_unknown": "Unexpected error",
        "upd_pause": "Pause", "upd_resume": "Resume", "upd_paused": "Paused... {p}%",
        "upd_reconnecting": "Connection is weak or lost - reconnecting automatically...", "upd_connecting": "Connecting...",
        "upd_verifying": "Verifying file... {p}%", "upd_eta": "{eta} left",
        "nav_hype": "HypeSquad", "nav_fake": "Fake Game", "fg_show_win": "Show window", "fg_show_tip": "Open the window visibly instead of placing it off-screen", "fg_win_hint": "Opens a real window named after the game (off-screen by default) that Discord desktop detects. Windows only.", "fg_no_csc": "csc.exe (.NET Framework) was not found on this PC", "fg_stub_fail": "Failed to prepare the window stub", "fg_preparing": "Preparing...",  "fg_no_exe": "This game has no Windows executable - remove it from the list", "fg_need_windows": "Fake game mode works on Windows only",  "fg_title": "Fake Game Launcher", "fg_idle": "Stopped", "fg_sync": "Update games", "fg_catalog": "Discord games", "fg_search": "Search for a game...", "fg_minutes": "Duration (min)", "fg_open": "Open", "fg_open_tip": "Keeps running until you stop it (must be the last game in the list)", "fg_add": "Add to list", "fg_queue": "Play list", "fg_queue_hint": "Games run in order, each for its own time. Double-click a time to edit it.", "fg_col_game": "Game", "fg_col_time": "Time", "fg_remove": "Remove", "fg_clear": "Clear all", "fg_loop": "Repeat list", "fg_loop_tip": "Start over when the list ends (not used if the last game is open-ended)", "fg_nothing": "Nothing playing", "fg_start": "Start", "fg_stop": "Stop", "fg_syncing": "Updating games...", "fg_sync_fail": "Couldn't update games", "fg_sync_ok": "Games updated: {n}", "fg_need_time": "Enter minutes or turn on \"Open\"", "fg_min": "min", "fg_open_last": "An open-ended game must be the last one in the list", "fg_connecting": "Connecting...", "fg_running": "Running", "fg_reconnecting": "Reconnecting...", "fg_stopping": "Stopping...", "fg_failed": "Failed to run", "fg_finished": "List finished", "fg_playing": "Now playing: {name}",  "hs_page_title": "HypeSquad Badge", "hs_title": "HypeSquad", "hs_checking": "Checking...", "hs_unavailable": "Couldn't check",
        "hs_hint": "The HypeSquad badge shows on your Discord profile. Pick the house you want, then press Apply.",
        "hs_bravery": "Bravery", "hs_brilliance": "Brilliance", "hs_balance": "Balance",
        "hs_current": "Current", "hs_has": "Current badge: {name}", "hs_none": "No HypeSquad badge on this account",
        "hs_pick": "Pick one of the three houses to change the badge", "hs_same": "This is already your current house",
        "hs_change_to": "The house will change to {name}", "hs_apply": "Apply badge", "hs_applying": "Applying...",
        "hs_done": "Badge changed to {name}", "hs_err_rejected": "Discord rejected the change - try again in a bit",
},
}
for _code, _d in EXTRA7.items():
    STR[_code].update(_d)


EXTRA8 = {
    "ar": {
        "rpc_title": "ديسكورد (Rich Presence)",
        "rpc_desc": "يظهر في بروفايلك على ديسكورد إنك بتستخدم BMX Quest Pro",
        "rpc_note": "لازم ديسكورد ديسكتوب يكون مفتوح على الجهاز",
        "rpc_on": "مفعّل", "rpc_off": "متوقف",
},
    "en": {
        "rpc_title": "Discord Rich Presence",
        "rpc_desc": "Shows on your Discord profile that you're using BMX Quest Pro",
        "rpc_note": "Discord desktop must be running on this device",
        "rpc_on": "On", "rpc_off": "Off",
},
}
for _code, _d in EXTRA8.items():
    STR[_code].update(_d)


EXTRA9 = {
    "ar": {
        "p_bind": "ربط بالحساب", "p_unbind": "فك الربط",
        "p_s_pinned": "مربوط",
        "p_bound_ok": "تم ربط البروكسي بحساب {name} (ثابت)",
        "p_unbound_ok": "تم فك الربط، الحساب رجع للتوزيع التلقائي",
        "p_bind_taken": "البروكسي ده مربوط بحساب تاني",
        "p_offline": "مفيش اتصال بالإنترنت دلوقتي، ماتغيّرش حالة أي بروكسي. جرّب تاني.",
        "p_all_failed": "كل البروكسيات فشلت في الفحص، غالبًا مشكلة اتصال. ماتحذفش حاجة.",
        "p_kept_pinned": "{n} فاشل اتساب (مربوط/محمي)",
    },
    "en": {
        "p_bind": "Bind to account", "p_unbind": "Unbind",
        "p_s_pinned": "pinned",
        "p_bound_ok": "Proxy bound to {name} (fixed)",
        "p_unbound_ok": "Unbound. The account is back on auto-assign",
        "p_bind_taken": "This proxy is bound to another account",
        "p_offline": "No internet right now, so no proxy status was changed. Try again.",
        "p_all_failed": "Every proxy failed the check, probably a connection problem. Nothing was deleted.",
        "p_kept_pinned": "{n} failed but kept (bound/protected)",
    },
}
for _code, _d in EXTRA9.items():
    STR[_code].update(_d)


EXTRA10 = {
    "ar": {
        "q_history": "السجل",
        "q_no_new": "مفيش كويستات جديدة دلوقتي. اللي اتعمل كله في «السجل».",
        "hist_title": "سجل الكويستات", "hist_search": "ابحث في السجل...",
        "hist_empty": "السجل فاضي لسه. أي كويست يكتمل هيتسجّل هنا تلقائيًا.",
        "hist_count": "{n} كويست مكتمل", "hist_col_name": "الكويست",
        "hist_clear": "مسح السجل", "hist_confirm": "اضغط تاني للتأكيد", "hist_cleared": "تم مسح السجل",
    },
    "en": {
        "q_history": "History",
        "q_no_new": "No new quests right now. Everything you've finished is in History.",
        "hist_title": "Quest history", "hist_search": "Search history...",
        "hist_empty": "History is empty. Completed quests are saved here automatically.",
        "hist_count": "{n} completed", "hist_col_name": "Quest",
        "hist_clear": "Clear history", "hist_confirm": "Press again to confirm", "hist_cleared": "History cleared",
    },
}
for _code, _d in EXTRA10.items():
    STR[_code].update(_d)


EXTRA11 = {
    "ar": {
        "o_title": "الأوربس", "o_earned": "اكتسبت", "o_available": "متاح تكسبه",
        "o_risk": "في خطر (ينتهي خلال {h} ساعة)", "o_lost": "ضاعت (انتهت)",
        "o_unsup": "غير مدعوم (مش هينفع)", "o_selected": "المحدد",
        "o_after": "إجمالي المكتسب بعد تنفيذ المحدد", "o_pct": "نسبة اللي كسبته",
        "o_unit": "Orbs", "o_quests": "{n} كويست", "o_gained": "اتكسب +{n} Orbs",
        "o_total_chip": "{n} Orbs مكتسبة", "f_orbs": "أوربس فقط",
        "o_tip_lost": "كويستات انتهت من غير ما تكتمل وفيها أوربس (بتتسجّل تلقائيًا وبتفضل محسوبة).",
        "o_tip_earned": "من الكويستات المكتملة (القائمة + السجل).",
        "o_dash_hint": "كل الأرقام محسوبة من الكويستات المحفوظة.",
    },
    "en": {
        "o_title": "Orbs", "o_earned": "Earned", "o_available": "Available to earn",
        "o_risk": "At risk (expires within {h}h)", "o_lost": "Lost (expired)",
        "o_unsup": "Unsupported (can't run)", "o_selected": "Selected",
        "o_after": "Earned total after running selection", "o_pct": "Earned share",
        "o_unit": "Orbs", "o_quests": "{n} quests", "o_gained": "+{n} Orbs earned",
        "o_total_chip": "{n} Orbs earned", "f_orbs": "Orbs only",
        "o_tip_lost": "Quests that expired uncompleted and had Orbs (recorded automatically, stays counted).",
        "o_tip_earned": "From completed quests (list + history).",
        "o_dash_hint": "All numbers come from saved quests — no Discord request.",
    },
}
for _code, _d in EXTRA11.items():
    STR[_code].update(_d)

EXTRA12 = {
    "ar": {},
    "en": {},
}
for _code, _d in EXTRA12.items():
    STR[_code].update(_d)


EXTRA11 = {
    "ar": {
        "p_bind": "ربط بحسابات", "p_unlink": "فك الربط", "p_unlinked": "اتشال البروكسي من {n} حساب",
        "p_none_linked": "البروكسي ده مش مربوط بأي حساب",
        "lk_title": "ربط البروكسيات بالحسابات",
        "lk_sub": "حدّد بروكسيات من الجدول (Ctrl/Shift لأكتر من واحد)، وبعدين اختار الحسابات هنا",
        "lk_mode": "طريقة الربط",
        "lk_mode_pool": "المحدد ↔ المحدد", "lk_mode_one": "واحد لواحد", "lk_mode_all": "كله ليوزر",
        "lk_accounts": "الحسابات", "lk_n_proxies": "{n} بروكسي",
        "lk_pick_accounts": "علّم حساب واحد على الأقل",
        "lk_pick_proxies": "حدّد بروكسي واحد على الأقل من الجدول (أو اختار «كله ليوزر»)",
        "lk_prev_pool": "{p} بروكسي هتتربط بكل حساب من الـ {u} المتعلّمين (لو واحد وقع بيشتغل اللي بعده)",
        "lk_prev_one": "{n} حساب هياخدوا بروكسي لكل واحد بالترتيب",
        "lk_prev_short": "{n} حساب مش هيلاقوا بروكسي",
        "lk_prev_extra": "{n} بروكسي زيادة مش هيتستخدموا",
        "lk_apply": "تطبيق الربط", "lk_unbind": "فك ربط المتعلّمين",
        "lk_done_pool": "اتربط {p} بروكسي بـ {u} حساب", "lk_done_one": "اتربط {n} حساب (بروكسي لكل حساب)",
        "lk_done_unbind": "اتفك ربط {n} حساب، ورجعوا للتوزيع التلقائي",
    },
    "en": {
        "p_bind": "Link to accounts", "p_unlink": "Unlink", "p_unlinked": "Proxy removed from {n} account(s)",
        "p_none_linked": "This proxy isn't linked to any account",
        "lk_title": "Link proxies to accounts",
        "lk_sub": "Select proxies in the table (Ctrl/Shift for several), then pick the accounts here",
        "lk_mode": "Link mode",
        "lk_mode_pool": "Selected ↔ Selected", "lk_mode_one": "One to one", "lk_mode_all": "All to user",
        "lk_accounts": "Accounts", "lk_n_proxies": "{n} proxies",
        "lk_pick_accounts": "Tick at least one account",
        "lk_pick_proxies": "Select at least one proxy in the table (or choose \"All to user\")",
        "lk_prev_pool": "{p} proxies will be linked to each of the {u} ticked accounts (if one fails, the next one is used)",
        "lk_prev_one": "{n} accounts will get one proxy each, in order",
        "lk_prev_short": "{n} accounts won't get a proxy",
        "lk_prev_extra": "{n} extra proxies won't be used",
        "lk_apply": "Apply link", "lk_unbind": "Unlink ticked",
        "lk_done_pool": "Linked {p} proxies to {u} account(s)", "lk_done_one": "Linked {n} account(s), one proxy each",
        "lk_done_unbind": "Unlinked {n} account(s); back to auto-assign",
    },
}
for _code, _d in EXTRA11.items():
    STR[_code].update(_d)


# ═══════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════
EXTRA13 = {
    "ar": {
        "ext_btn": "استخراج تلقائي",
        "ext_title": "استخراج التوكنز من الجهاز",
        "ext_sub": "البحث التلقائي في Discord والمتصفحات",
        "ext_scanning": "جاري البحث…",
        "ext_validating": "جاري التحقق من {n} توكن…",
        "ext_found_n": "تم العثور على {n} توكن صالح",
        "ext_none_found": "مفيش توكنز موجودة على الجهاز",
        "ext_none_valid": "مفيش توكنز صالحة",
        "ext_unknown_user": "مستخدم مجهول",
        "ext_summary": "توكن صالح: {valid}",
        "ext_add": "إضافة المحدد",
        "ext_none_selected": "اختار توكن واحد على الأقل",
        "ext_adding": "جاري إضافة {n} حساب…",
        "ext_add_failed": "فشلت الإضافة",
        "ext_validating_progress": "جاري التحقق {cur}/{total}…",
        "ext_scanning_source": "جاري البحث في {name}…",
        "ext_scan_done": "تم العثور على {n} توكن",
    },
    "en": {
        "ext_btn": "Auto-extract",
        "ext_title": "Extract tokens from this device",
        "ext_sub": "Auto-scan installed Discord apps and browsers",
        "ext_scanning": "Scanning…",
        "ext_validating": "Validating {n} token(s)…",
        "ext_found_n": "Found {n} valid token(s)",
        "ext_none_found": "No tokens found on this device",
        "ext_none_valid": "No valid tokens",
        "ext_unknown_user": "Unknown user",
        "ext_summary": "Valid tokens: {valid}",
        "ext_add": "Add selected",
        "ext_none_selected": "Select at least one token",
        "ext_adding": "Adding {n} account(s)…",
        "ext_add_failed": "Add failed",
        "ext_validating_progress": "Validating {cur}/{total}…",
        "ext_scanning_source": "Scanning {name}…",
        "ext_scan_done": "Found {n} token(s)",
    },
}
for _code, _d in EXTRA13.items():
    STR[_code].update(_d)


EXTRA14 = {
    "ar": {
        "gen_title": "عام",
        "sfx_title": "أصوات الواجهة",
        "sfx_desc": "نقرة هادية + أصوات لبدء وانتهاء الكويستات والتنبيهات",
        "sfx_vol": "مستوى الصوت",
        "startup_title": "التشغيل مع ويندوز",
        "startup_desc": "يفتح البرنامج تلقائيًا أول ما تشغّل الجهاز (من غير شاشة البداية)",
        "startup_note": "تقدر توقفه في أي وقت من هنا",
        "startup_failed": "تعذّر تغيير إعداد التشغيل مع ويندوز",
        "startup_unsupported": "متاح على ويندوز بس",
    },
    "en": {
        "gen_title": "General",
        "sfx_title": "Interface sounds",
        "sfx_desc": "A calm click plus sounds for quest start/finish and notifications",
        "sfx_vol": "Volume",
        "startup_title": "Start with Windows",
        "startup_desc": "Opens the app automatically when you turn on your PC (no splash screen)",
        "startup_note": "You can turn it off here at any time",
        "startup_failed": "Couldn't change the Start with Windows setting",
        "startup_unsupported": "Available on Windows only",
    },
}
for _code, _d in EXTRA14.items():
    STR[_code].update(_d)


EXTRA15 = {
    "ar": {
},
    "en": {
},
}
for _code, _d in EXTRA15.items():
    STR[_code].update(_d)


EXTRA16 = {
    "ar": {
        "p_col_orbs": "أوربس", "p_orbs_btn": "أوربس", "p_orbs_checking": "بنفحص الأوربس عبر البروكسي...",
        "p_orbs_title": "أوربس عبر البروكسي", "p_orbs_acc": "الحساب المستخدم في الفحص",
        "p_orbs_now": "المتاح عبر البروكسي ده", "p_orbs_base": "المتاح في آخر قايمة محفوظة",
        "p_orbs_quests": "{n} كويست", "p_orbs_unit": "{o} أوربس",
        "p_orbs_more": "زيادة: +{d} أوربس عن القايمة المحفوظة",
        "p_orbs_same": "نفس الأوربس بالظبط — مفيش زيادة",
        "p_orbs_less": "أقل: {d} أوربس عن القايمة المحفوظة",
        "p_orbs_zero": "صفر — مفيش كويستات بأوربس متاحة عبر البروكسي ده (الدولة ممكن تكون ملهاش كويستات)",
        "p_orbs_nobase": "مفيش قايمة محفوظة للمقارنة — افتح الكويستات مرة الأول",
        "p_orbs_note": "النتيجة بتعكس اللي ديسكورد بيرجّعه للحساب من دولة البروكسي ده دلوقتي، والدول بتختلف.",
        "p_orbs_no_account": "مفيش حساب متاح للفحص — ضيف حساب الأول",
        "p_orbs_close": "تمام", "p_orbs_wait": "استنى شوية قبل ما تفحص نفس البروكسي تاني",
    },
    "en": {
        "p_col_orbs": "Orbs", "p_orbs_btn": "Orbs", "p_orbs_checking": "Checking orbs through the proxy...",
        "p_orbs_title": "Orbs through this proxy", "p_orbs_acc": "Account used for the check",
        "p_orbs_now": "Available through this proxy", "p_orbs_base": "Available in the last saved list",
        "p_orbs_quests": "{n} quests", "p_orbs_unit": "{o} Orbs",
        "p_orbs_more": "More: +{d} Orbs vs the saved list",
        "p_orbs_same": "Exactly the same Orbs — no increase",
        "p_orbs_less": "Less: {d} Orbs vs the saved list",
        "p_orbs_zero": "Zero — no Orb quests are available through this proxy (the country may have none)",
        "p_orbs_nobase": "No saved list to compare with — open the quests page once first",
        "p_orbs_note": "The result reflects what Discord returns to this account from this proxy's country right now; countries differ.",
        "p_orbs_no_account": "No account available for the check — add one first",
        "p_orbs_close": "OK", "p_orbs_wait": "Wait a moment before checking this proxy again",
    },
}
for _code, _d in EXTRA16.items():
    STR[_code].update(_d)


EXTRA17 = {
    "ar": {
        "bg_title": "الثيم", "bg_hint": "اختار الثيم اللي يريّحك، بيتطبّق فورًا وتتحفظ",
        "bg_twilight": "شفق", "bg_royal": "ذهب ملكي", "bg_abyss": "أعماق",
        "bg_emerald": "زمرّد", "bg_dusk": "غروب", "bg_obsidian": "سبج",
        "th_title": "اختار الثيم", "th_sub": "تقدر تغيّره بعدين من الإعدادات", "th_continue": "متابعة",
        "p_orbs_tip": "افحص الأوربس عبر البروكسي ده",
    },
    "en": {
        "bg_title": "Theme", "bg_hint": "Pick the look you like. It applies instantly and is saved",
        "bg_twilight": "Twilight", "bg_royal": "Royal Gold", "bg_abyss": "Abyss",
        "bg_emerald": "Emerald", "bg_dusk": "Dusk", "bg_obsidian": "Obsidian",
        "th_title": "Choose your theme", "th_sub": "You can change it later in Settings", "th_continue": "Continue",
        "p_orbs_tip": "Check Orbs through this proxy",
    },
}
for _code, _d in EXTRA17.items():
    STR[_code].update(_d)


EXTRA18 = {
    "ar": {
        "p_bind_me": "ربط بحسابي", "p_select_all": "تحديد الكل / إلغاء التحديد", "p_sel_count": "محدد: {n}",
        "p_no_account": "افتح حساب الأول عشان تربط البروكسي بيه",
        "p_linked_here": "اتربط {n} بروكسي بحساب {name}",
        "p_conflict_title": "مربوط بحساب تاني",
        "p_conflict_body": "{n} من المحدد مربوط بالفعل بـ {names}. تربطه بحساب {me} كمان؟",
        "p_conflict_all": "اربط كمان", "p_conflict_skip": "تخطي المربوط",
        "p_none_new_link": "مفيش بروكسي اتربط",
        "p_deleted_n": "اتحذف {n} بروكسي", "p_enabled_n": "اتفعّل {n} بروكسي", "p_disabled_n": "اتعطّل {n} بروكسي",
    },
    "en": {
        "p_bind_me": "Link to me", "p_select_all": "Select all / clear", "p_sel_count": "Selected: {n}",
        "p_no_account": "Open an account first to link proxies to it",
        "p_linked_here": "Linked {n} proxies to {name}",
        "p_conflict_title": "Already linked to another account",
        "p_conflict_body": "{n} of the selected is already linked to {names}. Link it to {me} too?",
        "p_conflict_all": "Link too", "p_conflict_skip": "Skip linked",
        "p_none_new_link": "Nothing was linked",
        "p_deleted_n": "Deleted {n} proxies", "p_enabled_n": "Enabled {n} proxies", "p_disabled_n": "Disabled {n} proxies",
    },
}
for _code, _d in EXTRA18.items():
    STR[_code].update(_d)


EXTRA19 = {
    "ar": {
        "qp_refresh": "تحديث القائمة",
        "qp_filter": "فلتر", "qp_filter_clear": "مسح الفلتر",
        "qp_orbs_only": "أوربس بس", "qp_orbs_only_tip": "يعرض كويستات الأوربس بس (من غير سكنات أو جوايز تانية)",
        "qp_run_sel": "شغّل المحدد ({n})",
        "qp_sel_all": "تحديد الكل", "qp_sel_none": "إلغاء التحديد",
        "qp_pick_sel": "المحدد {n} · هتاخد <b style='color:#F6B73C'>{o}</b> أوربس",
        "qp_pick_all": "كل الجاهز ({n}) · هتاخد <b style='color:#F6B73C'>{o}</b> أوربس",
        "qp_sel_hint": "اضغط على أي كارت لتحديده وشغّل المحدد بس",
        "qp_ready_n": "{n} كويست جاهز للتشغيل",
        "qp_no_ready": "مفيش كويستات جاهزة للتشغيل",
        "qp_run_title": "جاري التشغيل · {a} من {b}",
        "qp_orbs_avail": "أوربس متاح",
        "qp_done_of": "اكتمل {a} من {b}",
        "qp_run_all": "شغّل كل الجاهز ({n})",
        "qp_stop_all": "إيقاف الكل",
        "qp_tab_ready": "جاهز", "qp_tab_running": "شغّال", "qp_tab_done": "مكتمل",
        "qp_tab_expired": "منتهي",
        "qp_search": "ابحث باسم الكويست أو اللعبة",
        "qp_run": "شغّل", "qp_stop": "إيقاف", "qp_wait": "في الانتظار",
        "qp_running_now": "شغّال دلوقتي",
        "splash_skip": "تخطي",
        "qp_el": "مضى", "qp_left": "باقي",
        "qp_time_line": "⏱ مضى {el} · المتبقي تقريبًا {left}",
        "qp_finishing": "اكتمل بنجاح",
        "qp_failed": "فشل", "qp_skipped": "اتخطّى",
        "qp_done_badge": "اكتمل", "qp_expired_badge": "منتهي",
        "qp_all_done": "خلّصت {n} كويست",
        "qp_all_done_sub": "تم تشغيل المطلوب بنجاح",
        "qp_gained": "+{n} أوربس",
        "qp_stopped": "اتوقّف التشغيل",
        "qp_empty_ready": "مفيش كويستات جاهزة دلوقتي",
        "qp_empty_running": "مفيش حاجة شغّالة دلوقتي",
        "qp_empty_done": "لسه ماكملتش أي كويست",
        "qp_empty_expired": "مفيش كويستات منتهية",
        "qp_empty_search": "مفيش نتائج للبحث ده",
    },
    "en": {
        "qp_refresh": "Refresh list",
        "qp_filter": "Filter", "qp_filter_clear": "Clear filter",
        "qp_orbs_only": "Orbs only", "qp_orbs_only_tip": "Show Orbs-only quests (no skins or other rewards)",
        "qp_run_sel": "Run selected ({n})",
        "qp_sel_all": "Select all", "qp_sel_none": "Clear selection",
        "qp_pick_sel": "{n} selected · you'll get <b style='color:#F6B73C'>{o}</b> Orbs",
        "qp_pick_all": "All ready ({n}) · you'll get <b style='color:#F6B73C'>{o}</b> Orbs",
        "qp_sel_hint": "Click any card to select it, then run only the selected",
        "qp_ready_n": "{n} quests ready to run",
        "qp_no_ready": "No quests ready to run",
        "qp_run_title": "Running · {a} of {b}",
        "qp_orbs_avail": "Orbs available",
        "qp_done_of": "{a} of {b} completed",
        "qp_run_all": "Run all ready ({n})",
        "qp_stop_all": "Stop all",
        "qp_tab_ready": "Ready", "qp_tab_running": "Running", "qp_tab_done": "Completed",
        "qp_tab_expired": "Expired",
        "qp_search": "Search by quest or game name",
        "qp_run": "Run", "qp_stop": "Stop", "qp_wait": "Queued",
        "qp_running_now": "Running now",
        "splash_skip": "Skip",
        "qp_el": "Elapsed", "qp_left": "Left",
        "qp_time_line": "⏱ Elapsed {el} · about {left} left",
        "qp_finishing": "Completed successfully",
        "qp_failed": "Failed", "qp_skipped": "Skipped",
        "qp_done_badge": "Completed", "qp_expired_badge": "Expired",
        "qp_all_done": "Finished {n} quests",
        "qp_all_done_sub": "Everything requested ran successfully",
        "qp_gained": "+{n} Orbs",
        "qp_stopped": "Run stopped",
        "qp_empty_ready": "No quests ready right now",
        "qp_empty_running": "Nothing is running right now",
        "qp_empty_done": "You haven't completed any quest yet",
        "qp_empty_expired": "No expired quests",
        "qp_empty_search": "No results for that search",
    },
}
for _code, _d in EXTRA19.items():
    STR[_code].update(_d)

EXTRA20 = {
    "ar": {
        "nav_fake": "ألعاب الكمبيوتر", "nav_fake_ps": "ألعاب بلايستيشن", "nav_fake_xbox": "ألعاب إكسبوكس",
        "fgxb_title": "اللعب المزيف — إكسبوكس",
        "fgxb_catalog": "ألعاب إكسبوكس (كتالوج ديسكورد)",
        "fgxb_hint": "بيظهر على بروفايلك «Playing X on Xbox» بأيقونة اللعبة الرسمية، من غير ويندوز ولا ديسكورد ديسكتوب.",
        "nav_lab": "ميزات إضافية",
        "lab_title": "ميزات إضافية",
        "lab_hint": "تتحكم في شكل حسابك على ديسكورد: الجهاز، الحالة، ونشاط مخصص (لعب/ستريم/استماع/مشاهدة) من غير ما تفتح أي حاجة.",
        "lab_device": "الجهاز",
        "lab_dev_desktop": "كمبيوتر",
        "lab_dev_ios": "آيفون",
        "lab_dev_android": "أندرويد",
        "lab_status": "الحالة",
        "lab_st_online": "متصل",
        "lab_st_idle": "خامل",
        "lab_st_dnd": "مشغول",
        "lab_st_invisible": "مخفي",
        "lab_activity": "النشاط",
        "lab_ty_playing": "لعب",
        "lab_ty_streaming": "ستريم",
        "lab_ty_listening": "استماع",
        "lab_ty_watching": "مشاهدة",
        "lab_ty_competing": "منافسة",
        "lab_ty_custom": "حالة مخصصة",
        "lab_name": "الاسم (اسم اللعبة أو النشاط)",
        "lab_details": "التفاصيل (اختياري)",
        "lab_state": "السطر التاني (اختياري)",
        "lab_url": "رابط الستريم (twitch.tv أو youtube.com)",
        "lab_emoji": "إيموجي (اختياري)",
        "lab_custom_text": "نص الحالة",
        "lab_timer": "إظهار الوقت المنقضي",
        "lab_duration": "المدة بالدقايق (0 = مفتوح)",
        "lab_need_name": "اكتب اسم النشاط",
        "lab_bad_url": "الرابط لازم يكون https من twitch.tv أو youtube.com",
        "lab_need_custom": "اكتب نص الحالة أو إيموجي",
        "lab_active": "شغّال: {name}",
        "fg_title": "اللعب المزيف — كمبيوتر",
        "fgps_title": "اللعب المزيف — بلايستيشن",
        "fgps_catalog": "ألعاب بلايستيشن (كتالوج ديسكورد)",
        "fgps_use_ps4": "PS4 بدل PS5",
        "fgps_ps4_tip": "يظهر «Playing X on PlayStation 4» بدل PlayStation 5",
        "fgps_hint": "بيظهر على بروفايلك «Playing X on PlayStation» بأيقونة اللعبة الرسمية، من غير ويندوز ولا ديسكورد ديسكتوب.",
        "fgps_connect_fail": "فشل الاتصال بديسكورد — جرّب تاني",
        "fgps_no_token": "الحساب ده مالوش توكن محفوظ",
    },
    "en": {
        "nav_fake": "PC Games", "nav_fake_ps": "PlayStation Games", "nav_fake_xbox": "Xbox Games",
        "fgxb_title": "Fake Game - Xbox",
        "fgxb_catalog": "Xbox games (Discord catalog)",
        "fgxb_hint": "Shows \"Playing X on Xbox\" on your profile with the game's official icon. No Windows or Discord desktop needed.",
        "nav_lab": "Extra Features",
        "lab_title": "Extra Features",
        "lab_hint": "Control how your account looks on Discord: device, status and a custom activity (playing/streaming/listening/watching) without running anything.",
        "lab_device": "Device",
        "lab_dev_desktop": "Desktop",
        "lab_dev_ios": "iPhone",
        "lab_dev_android": "Android",
        "lab_status": "Status",
        "lab_st_online": "Online",
        "lab_st_idle": "Idle",
        "lab_st_dnd": "Do not disturb",
        "lab_st_invisible": "Invisible",
        "lab_activity": "Activity",
        "lab_ty_playing": "Playing",
        "lab_ty_streaming": "Streaming",
        "lab_ty_listening": "Listening",
        "lab_ty_watching": "Watching",
        "lab_ty_competing": "Competing",
        "lab_ty_custom": "Custom status",
        "lab_name": "Name (game or activity)",
        "lab_details": "Details (optional)",
        "lab_state": "Second line (optional)",
        "lab_url": "Stream link (twitch.tv or youtube.com)",
        "lab_emoji": "Emoji (optional)",
        "lab_custom_text": "Status text",
        "lab_timer": "Show elapsed time",
        "lab_duration": "Duration in minutes (0 = open)",
        "lab_need_name": "Enter an activity name",
        "lab_bad_url": "Link must be https from twitch.tv or youtube.com",
        "lab_need_custom": "Enter status text or an emoji",
        "lab_active": "Active: {name}",
        "fg_title": "Fake Game - PC",
        "fgps_title": "Fake Game - PlayStation",
        "fgps_catalog": "PlayStation games (Discord catalog)",
        "fgps_use_ps4": "PS4 instead of PS5",
        "fgps_ps4_tip": "Shows \"Playing X on PlayStation 4\" instead of PlayStation 5",
        "fgps_hint": "Shows \"Playing X on PlayStation\" on your profile with the game's official icon. No Windows or Discord desktop needed.",
        "fgps_connect_fail": "Couldn't connect to Discord - try again",
        "fgps_no_token": "This account has no saved token",
    },
}
for _code, _d in EXTRA20.items():
    STR[_code].update(_d)


EXTRA21 = {
    "ar": {
        "sf_title": "الحماية من الحظر",
        "cd_title": "فترة انتظار — البرنامج شغال ومفيش أي خطأ",
        "cd_body": "بنستنى عمدًا قبل الكويست الجاي عشان نقلل خطر الحظر. هيكمل لوحده لما العداد يخلص، سيب البرنامج مفتوح.",
        "cd_ok": "تمام، فهمت", "cd_settings": "تغيير المدة",
        "cd_hint": "تقدر تقلل وقت الانتظار من الإعدادات ← الحماية من الحظر (تقليله بيزود خطر الحظر).", "cd_stop": "إيقاف التشغيل",
        "rl_title": "ديسكورد طلب إننا نستنى", "rl_body": "طلبات كتير ورا بعض (رمز 429). البرنامج مش مهنج، وهيكمل لوحده لما العداد يخلص.",
        "pb_title": "فيه حاجة ما تمتش", "pb_ok": "تمام", "err_code": "رمز",
        "err_captcha": "ديسكورد طالب تحقق (كابتشا) — افتح ديسكورد الرسمي وحل التحقق",
        "err_verify": "الحساب محتاج توثيق — افتح ديسكورد الرسمي ووثّق الحساب",
        "err_restricted": "ديسكورد مقيّد الحساب ده عن الكويست — بطّل تشغيل وراجع حالة الحساب",
        "sf_desc": "بيستنى حوالي دقيقة بين كل كويست والتاني، وبيستنى بعد كل كويست يخلص المدة اللي تختارها تحت.",
        "sf_note": "مُوصى بيه جدًا — التشغيل أبطأ بس خطر الحظر أقل بكتير.",
        "sf_on_toast": "تم تفعيل فترات الأمان",
        "sf_off_toast": "تم إيقاف فترات الأمان — على مسؤوليتك",
        "sf_off_title": "تقفل فترات الأمان؟",
        "sf_off_body": "تحذير: فترات الانتظار ({delay} دقيقة بين الكويستات و{gap} دقايق بين الإنهاء) هي اللي بتقلل احتمال إن ديسكورد يكتشف الأتمتة.\n\nلو قفلتها هيزيد خطر حظر الكويستات أو تقييد حسابك بشكل كبير.\n\nبالمتابعة إنت بتوافق إنك بتكمل على مسؤوليتك الكاملة، وإنك المسؤول الوحيد عن أي نتيجة.",
        "sf_off_confirm": "فاهم المخاطرة — إيقاف",
        "ob_checking": "بنفحص رصيد الأوربس...",
        "ob_check_failed": "ماقدرناش نفحص رصيد الأوربس — هنكمل عادي",
        "ob_warn_title": "رصيد أوربس عالي: {n}",
        "ob_warn_body": "الحساب ده فيه {n} أوربس (الحد الآمن أقل من {limit}).\n\nالرصيد الكبير ممكن يخلي الحساب تحت المراقبة، وممكن يوصل لحظر الكويستات (اتسجّل لحد سنة).\n\nمش مُوصى بتشغيل الكويستات دلوقتي. الأفضل تصرف أو تستبدل الأوربس الأول وبعدين ترجع.\n\nلو كملت إنت بتتحمل المخاطرة.",
        "ob_warn_confirm": "أتحمل المخاطرة — كمّل",
    },
    "en": {
        "sf_title": "Anti-ban protection",
        "cd_title": "Cooldown - the app is working, this is not an error",
        "cd_body": "Waiting on purpose before the next quest to lower the ban risk. It continues by itself when the timer ends, so keep the app open.",
        "cd_ok": "OK, got it", "cd_settings": "Change wait",
        "cd_hint": "You can shorten the wait in Settings → Anti-ban protection (shorter means a higher ban risk).", "cd_stop": "Stop run",
        "rl_title": "Discord asked us to wait", "rl_body": "Too many requests (code 429). The app is not frozen and continues when the timer ends.",
        "pb_title": "Something didn't finish", "pb_ok": "OK", "err_code": "code",
        "err_captcha": "Discord wants a captcha — open the official Discord app and complete it",
        "err_verify": "The account needs verification — verify it in the official Discord app",
        "err_restricted": "Discord restricted this account from the quest — stop running and check account standing",
        "sf_desc": "Waits about 1 minute between quests and waits after each completed quest for the time you pick below.",
        "sf_note": "Strongly recommended — runs are slower, but the ban risk is much lower.",
        "sf_on_toast": "Anti-ban delays enabled",
        "sf_off_toast": "Anti-ban delays disabled — at your own risk",
        "sf_off_title": "Turn off the anti-ban delays?",
        "sf_off_body": "Warning: the waiting periods ({delay} min between quests and {gap} min between completions) are what lowers the chance of Discord detecting the automation.\n\nTurning them off significantly increases the risk of a Quests ban or an account restriction.\n\nBy continuing you accept that you proceed strictly at your own risk and responsibility, and that you alone are responsible for any consequences.",
        "sf_off_confirm": "I understand the risk — turn off",
        "ob_checking": "Checking your Orbs balance...",
        "ob_check_failed": "Couldn't check your Orbs balance — continuing",
        "ob_warn_title": "High Orbs balance: {n}",
        "ob_warn_body": "This account holds {n} Orbs (the safe limit is under {limit}).\n\nA large Orbs balance can flag an account for monitoring and can lead to a Quests ban (reported as long as 1 year).\n\nIt is strongly recommended NOT to farm or complete quests right now. Spend or redeem your Orbs first, then come back.\n\nIf you continue anyway, you accept the risk.",
        "ob_warn_confirm": "I accept the risk — continue",
    },
}
for _code, _d in EXTRA21.items():
    STR[_code].update(_d)


EXTRA22 = {"ar": {'err_401': 'التوكن مش صالح أو انتهت صلاحيته (رمز 401). ده بيحصل لو غيرت الباسورد أو عملت تسجيل خروج. هات توكن جديد وضيف الحساب تاني.', 'token_invalid': 'التوكن غير صالح (رمز 401). اتأكد إنك نسخته كامل، أو هات توكن جديد.', 'stats_token_invalid': 'التوكن غير صالح (رمز 401). ضيف الحساب بتوكن جديد.', 'token_wrong_format': 'ده مش شكل توكن ديسكورد. انسخه كامل من غير مسافات أو علامات تنصيص.', 'token_forbidden': 'ديسكورد رفض التوكن ده (رمز 403). افتح ديسكورد الرسمي واتأكد إن الحساب مش مقفول أو محتاج توثيق.', 'token_rate_limited': 'محاولات كتير ورا بعض (رمز 429). استنى دقيقتين وجرّب تاني.', 'err_403': 'ديسكورد منع الطلب (رمز 403). ممكن الحساب مقيّد أو الـ IP محظور. راجع الحساب في ديسكورد أو غيّر البروكسي.', 'err_404': 'المطلوب مش موجود (رمز 404)، غالبًا الكويست انتهى. دوس تحديث القائمة.', 'err_429': 'طلبات كتير (رمز 429). استنى شوية وجرّب تاني، وما تكررش الضغط.', 'err_5xx': 'العطل من سيرفرات ديسكورد نفسها (رمز 5xx)، مش من عندك. جرّب بعد كام دقيقة.', 'err_network': 'مفيش اتصال بديسكورد. اتأكد من النت، ولو البروكسي شغال اقفله أو غيّره.', 'err_timeout': 'ديسكورد ما ردش في الوقت المحدد. النت أو البروكسي بطيء، جرّب تاني.', 'err_gateway': 'فشل الاتصال بخدمة الألعاب (Gateway). اتأكد من النت أو البروكسي، ولو التوكن قديم ضيفه من جديد.', 'err_unknown': 'حصلت مشكلة غير متوقعة. اقفل البرنامج وافتحه، ولو اتكررت ابعت ملف crash.log للمطوّر.', 'stats_fail': 'فشل تحميل الإحصائيات. اتأكد من النت ودوس تحديث.', 'hs_unavailable': 'تعذر الفحص — اتأكد من النت والتوكن', 'fg_sync_fail': 'فشل تحديث قائمة الألعاب. اتأكد من النت وجرّب تاني.', 'ob_check_failed': 'ماقدرناش نفحص رصيد الأوربس (مشكلة اتصال)، هنكمل. راجع رصيدك بنفسك.', 'crash_msg': 'حصل خطأ داخلي في البرنامج ({err}). اتسجل في crash.log، ابعته للمطوّر.'},
           "en": {'err_401': 'Your token is invalid or expired (code 401). This happens after a password change or logout. Get a new token and add the account again.', 'token_invalid': 'Invalid token (code 401). Make sure you copied all of it, or get a new one.', 'stats_token_invalid': 'Invalid token (code 401). Add the account with a new token.', 'token_wrong_format': "That doesn't look like a Discord token. Copy all of it, without spaces or quotes.", 'token_forbidden': "Discord refused this token (code 403). Open official Discord and check the account isn't locked or awaiting verification.", 'token_rate_limited': 'Too many attempts (code 429). Wait two minutes and try again.', 'err_403': 'Discord blocked the request (code 403). The account may be restricted or the IP blocked. Check the account or switch proxy.', 'err_404': 'Not found (code 404), the quest has probably ended. Refresh the list.', 'err_429': 'Too many requests (code 429). Wait a bit and try again without repeated clicks.', 'err_5xx': "Discord's own servers failed (code 5xx), not your side. Try again in a few minutes.", 'err_network': "Can't reach Discord. Check your internet, and turn off or change the proxy.", 'err_timeout': "Discord didn't answer in time. Slow connection or proxy, try again.", 'err_gateway': "Couldn't connect to the games service (Gateway). Check internet/proxy; if the token is old, add it again.", 'err_unknown': 'Something unexpected happened. Restart the app; if it repeats, send crash.log to the developer.', 'stats_fail': "Couldn't load stats. Check your connection and refresh.", 'hs_unavailable': "Couldn't check — verify connection and token", 'fg_sync_fail': "Couldn't update the games list. Check your connection and retry.", 'ob_check_failed': "Couldn't check your Orbs balance (connection issue); continuing. Check it yourself.", 'crash_msg': 'An internal error occurred ({err}). It was saved to crash.log, send it to the developer.'}}
for _code, _d in EXTRA22.items():
    STR[_code].update(_d)


EXTRA23 = {"ar": {'sp_label': 'المدة بعد كل كويست يخلص', 'sp_value': '{n} دقيقة', 'sp_warn_title': 'تقلل مدة الانتظار؟', 'sp_warn_body': 'المدة هتبقى {n} دقيقة. كل ما تقل المدة خطر حظر الكويستات بيزيد، وبتكمل على مسؤوليتك.', 'sp_warn_ok': 'موافق، قلّل المدة'},
           "en": {'sp_label': 'Wait after each completed quest', 'sp_value': '{n} min', 'sp_warn_title': 'Shorten the wait?', 'sp_warn_body': 'The wait will be {n} min. A shorter wait raises the risk of a Quests ban, and you proceed at your own risk.', 'sp_warn_ok': 'OK, shorten it'}}
for _code, _d in EXTRA23.items():
    STR[_code].update(_d)


EXTRA24 = {"ar": {'as_title': 'حالة الحساب', 'as_balance': 'رصيد الأوربس', 'as_standing': 'تقييم ديسكورد للحساب', 'as_quests': 'الكويستات', 'as_rate': 'الريت ليميت', 'as_note': 'الريت ليميت المعروض هو اللي البرنامج قابله بس. غياب التحذيرات مش ضمان إن الحساب مش متراقب.', 'as_unknown': 'غير متاح', 'as_st_good': 'سليم', 'as_st_limited': 'مقيّد', 'as_st_very_limited': 'مقيّد جدًا', 'as_st_at_risk': 'في خطر', 'as_st_suspended': 'موقوف', 'as_blocked': 'محظورة لحد {d}', 'as_open': 'مفيش حظر', 'as_wait': 'استنى {time}', 'as_none': 'مفيش حاليًا', 'as_stop': 'ديسكورد حاظر الكويستات على الحساب ده لحد {d}. مش هنشغّل حاجة قبل الميعاد ده.'},
           "en": {'as_title': 'Account status', 'as_balance': 'Orbs balance', 'as_standing': 'Discord account standing', 'as_quests': 'Quests', 'as_rate': 'Rate limit', 'as_note': "Rate limit shows only what this app has hit. No warnings doesn't guarantee the account isn't being watched.", 'as_unknown': 'Unavailable', 'as_st_good': 'All good', 'as_st_limited': 'Limited', 'as_st_very_limited': 'Very limited', 'as_st_at_risk': 'At risk', 'as_st_suspended': 'Suspended', 'as_blocked': 'Blocked until {d}', 'as_open': 'No block', 'as_wait': 'Wait {time}', 'as_none': 'None right now', 'as_stop': 'Discord has blocked quests on this account until {d}. Nothing will be run before then.'}}
for _code, _d in EXTRA24.items():
    STR[_code].update(_d)


_lang = {"code": "ar"}


def L() -> str:
    return _lang["code"]


def t(key: str, **kw) -> str:
    d = STR.get(L(), STR["ar"])
    s = d.get(key) or STR["en"].get(key) or key
    try:
        return s.format(**kw)
    except Exception:
        return s


def apply_direction():
    QApplication.setLayoutDirection(
        Qt.RightToLeft if L() == "ar" else Qt.LeftToRight
    )

EXTRA25 = {"ar": {'nav_status': 'حالة الحساب', 'as_sub': 'كل اللي يخص صحة حسابك في مكان واحد', 'as_refresh': 'افحص دلوقتي', 'as_checked': 'آخر فحص {time}', 'as_never': 'لسه ما اتفحصش', 'as_viol': 'المخالفات النشطة', 'as_viol_none': 'مفيش مخالفات نشطة', 'as_viol_item': 'مخالفة', 'as_until': 'لحد {d}', 'as_orbs_hint': 'يفضل رصيدك يفضل أقل من {n} أوربس', 'as_pace': 'حماية الحظر', 'as_pace_off': 'مقفولة', 'as_pace_ready': 'جاهز تبدأ كويست', 'as_sec': 'أمان الحساب', 'as_email': 'الإيميل متأكد', 'as_mfa': 'التحقق بخطوتين', 'as_phone': 'رقم الموبايل', 'as_yes': 'مفعّل', 'as_no': 'مش مفعّل', 'as_b_enroll': 'الاشتراك في الكويستات', 'as_b_heartbeat': 'متابعة اللعب', 'as_b_video': 'تقدم الفيديو', 'as_b_me': 'قائمة الكويستات', 'as_b_other': 'طلبات تانية'},
           "en": {'nav_status': 'Account status', 'as_sub': "Everything about your account's health in one place", 'as_refresh': 'Check now', 'as_checked': 'Last checked {time}', 'as_never': 'Not checked yet', 'as_viol': 'Active violations', 'as_viol_none': 'No active violations', 'as_viol_item': 'Violation', 'as_until': 'Until {d}', 'as_orbs_hint': 'Try to keep your balance under {n} Orbs', 'as_pace': 'Anti-ban pacing', 'as_pace_off': 'Off', 'as_pace_ready': 'Ready to start a quest', 'as_sec': 'Account security', 'as_email': 'Email verified', 'as_mfa': 'Two-factor auth', 'as_phone': 'Phone number', 'as_yes': 'On', 'as_no': 'Off', 'as_b_enroll': 'Quest enrollment', 'as_b_heartbeat': 'Play heartbeat', 'as_b_video': 'Video progress', 'as_b_me': 'Quest list', 'as_b_other': 'Other requests'}}
for _code, _d in EXTRA25.items():
    STR[_code].update(_d)
