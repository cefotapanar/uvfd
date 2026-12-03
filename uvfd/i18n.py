# -*- coding: utf-8 -*-
"""
Macedonian / English texts for everything except the parameter names - those
stay in English exactly as the manual prints them, so they match the PDF and
the keypad.
"""

from __future__ import annotations

_lang = "mk"

T = {
    # top bar
    "app_sub": ("Контролер за фреквентен регулатор", "Frequency inverter controller"),
    "settings": ("Подесувања", "Settings"),
    "read": ("Прочитај", "Read"),
    "load": ("Профили", "Profiles"),
    "read_tip": ("Прочитај ги сите параметри од фреквентниот и зачувај ги под име",
                 "Read every parameter from the drive and save it under a name"),
    "load_tip": ("Зачувани профили: спореди со фреквентниот и запиши ги разликите",
                 "Saved sets: compare with the drive and write the differences"),
    "connect": ("Поврзи", "Connect"),
    "disconnect": ("Прекини", "Disconnect"),
    "port": ("Порта", "Port"),
    "baud": ("Брзина", "Baud"),
    "format": ("Формат", "Format"),
    "address": ("Адреса", "Address"),
    "auto": ("Авто", "Auto"),
    "demo": ("ДЕМО (симулиран фреквентен)", "DEMO (simulated drive)"),
    "drive_tab": ("Фреквентен", "Drive"),
    "label_row": ("Ознака", "Label"),
    "label_unknown": ("непозната — постави ја еднаш", "unknown — set it once"),
    "model_no": ("Модел бр.", "Model No."),
    "type_row": ("Тип", "Type"),
    "type_g": ("G — константен момент", "G — constant torque"),
    "type_p": ("P — пумпи / вентилатори", "P — pumps / fans"),
    "supply_row": ("Напојување", "Supply"),
    "rated_v_row": ("Номинален напон (P7-08)", "Rated voltage (P7-08)"),
    "code_word": ("код", "code"),
    "igbt_row": ("IGBT модул", "IGBT module"),
    "motor_row": ("Мотор (поставено во P1)", "Motor (set in P1)"),
    "set_label": ("Постави ознака", "Set label"),
    "label_model": ("Модел", "Model"),
    "kw_label": ("Моќност", "Power"),
    "model_label_title": ("Кој фреквентен е ова?", "Which drive is this?"),
    "model_label_info": ("Фреквентниот преку кабелот не ја кажува својата моќност ни серискиот број — "
                         "кажува само број на модел (P7-10 = %d) и BIOS %s. Избери го моделот од натписната "
                         "плочка (или од табелите во упатствата) еднаш, и секој фреквентен со истиот број на "
                         "модел ќе се прикажува со оваа ознака.",
                         "Over the cable the drive tells neither its power nor a serial number — only a "
                         "model number (P7-10 = %d) and BIOS %s. Pick the model from the nameplate (or the "
                         "manuals' tables) once, and every drive with the same model number shows this label."),
    "factory_btn": ("Фабрички", "Factory"),
    "factory_btn_tip": ("Врати го фреквентниот на фабрички поставки (PP-01)",
                        "Reset the drive to factory settings (PP-01)"),
    "factory_title": ("Враќање на фабрички поставки", "Factory reset"),
    "factory_info": ("Ова е ресетот на самиот фреквентен (PP-01, како од тастатура), преку кабелот.<br><br>"
                     "• Моторот мора да е <b>запрен</b>.<br>"
                     "• Се враќаат и командите (P0-02) — <b>PC управувањето се исклучува</b>.<br>"
                     "• Се враќа и комуникацијата на <b>9600 · 8N2 · адреса 1</b>; UVFD сама повторно се поврзува.",
                     "This is the drive's own reset (PP-01, as from the keypad), over the cable.<br><br>"
                     "• The motor must be <b>stopped</b>.<br>"
                     "• Commands (P0-02) go back too — <b>PC control turns off</b>.<br>"
                     "• Communication goes back to <b>9600 · 8N2 · address 1</b>; UVFD reconnects by itself."),
    "factory_mode1": ("Фабрички, без параметрите на моторот (PP-01 = 1)  — препорачано",
                      "Factory, keeping the motor parameters (PP-01 = 1)  — recommended"),
    "factory_mode3": ("Фабрички, заедно со моторот (PP-01 = 3)  — само SU650",
                      "Factory, including the motor (PP-01 = 3)  — SU650 only"),
    "factory_mode2": ("Само избриши ја историјата на грешки (PP-01 = 2)", "Only clear the fault history (PP-01 = 2)"),
    "factory_keep": ("Прво зачувај ги сегашните поставки како профил (за да можеш да ги вратиш)",
                     "Save the current settings as a profile first (so you can bring them back)"),
    "factory_password": ("Лозинка (PP-00), ако има:", "Password (PP-00), if any:"),
    "factory_password_hint": ("празно = нема", "empty = none"),
    "factory_password_bad": ("Лозинката е број (0–65535).", "The password is a number (0–65535)."),
    "factory_go": ("Ресетирај", "Reset"),
    "factory_saving": ("Зачувување на сегашните поставки…", "Saving the current settings…"),
    "factory_running": ("Ресетирање…", "Resetting…"),
    "factory_saved_as": ("Пред ресет %s", "Before reset %s"),
    "factory_done": ("Фабричките поставки се вратени. Повторно поврзување на 9600 · 8N2 · #1…",
                     "Factory settings restored. Reconnecting at 9600 · 8N2 · #1…"),
    "faults_cleared": ("Историјата на грешки е избришана.", "Fault history cleared."),
    "conn_help": ("Помош за поврзување", "Connection help"),
    "help_short": ("Помош", "Help"),
    "find_drive": ("Пребарај фреквентен", "Find drive"),
    "search_cancelled": ("Пребарувањето е откажано.", "Search cancelled."),
    "find_drive_tip": ("Ги пробува сите брзини, формати и адреси 1–10 на избраната порта",
                       "Tries every baud, format and address 1–10 on the selected port"),
    "factory_link": ("Фабрички: 9600 · 8N2 · #1", "Factory: 9600 · 8N2 · #1"),
    "factory_link_tip": ("Програмата на фабричката врска на фреквентните (PD-00=5, PD-01=0, PD-02=1)",
                         "Set the program to the drives' factory link (PD-00=5, PD-01=0, PD-02=1)"),
    "factory_short": ("фабрички", "factory"),
    "searching": ("Се бара фреквентен на %s…", "Looking for the drive on %s…"),
    "trying": ("Пробувам %s   (%d / %d)", "Trying %s   (%d / %d)"),
    "found_at": ("Пронајден: %s", "Found: %s"),
    "refresh_ports": ("Освежи ги портите", "Refresh ports"),
    "not_connected": ("Не е поврзано", "Not connected"),
    "connecting": ("Се поврзува…", "Connecting…"),
    "connected": ("Поврзано", "Connected"),
    "link_lost": ("Нема одговор - провери го кабелот", "No answer - check the cable"),
    "update_available": ("Нова верзија %s — Ажурирај", "New version %s — Update"),
    "lang_tip": ("Јазик / Language", "Language / Јазик"),
    "theme_light": ("Светла тема", "Light theme"),
    "theme_dark": ("Темна тема", "Dark theme"),
    # drive identity
    "bios": ("BIOS", "BIOS"),
    "model": ("Модел", "Model"),
    "bios_new": ("НОВА", "NEW"),
    "bios_base": ("ОСНОВНА", "BASE"),
    "bios_known": ("позната", "known"),
    "bios_new_banner": ("Нова BIOS верзија %s — ја запомнив. Скенирај ја за да видиш што е различно од основната (%s).",
                        "New BIOS version %s — remembered. Scan it to see what differs from the base (%s)."),
    "bios_first_banner": ("Прва BIOS верзија %s — таа е основна. Скенирај ја еднаш за споредба со идните верзии.",
                          "First BIOS version %s — it is the base. Scan it once to compare future versions."),
    "scan": ("Скенирај", "Scan"),
    "scan_bios": ("Скенирај BIOS", "Scan BIOS"),
    "bios_window": ("BIOS верзии", "BIOS versions"),
    # status
    "st_run_fwd": ("РАБОТИ  ▶ НАПРЕД", "RUNNING  ▶ FORWARD"),
    "st_run_rev": ("РАБОТИ  ◀ НАЗАД", "RUNNING  ◀ REVERSE"),
    "st_stop": ("ЗАПРЕН", "STOPPED"),
    "st_fault": ("ГРЕШКА", "FAULT"),
    "st_offline": ("НЕМА ВРСКА", "OFFLINE"),
    # control
    "control": ("Управување", "Control"),
    "fwd": ("НАПРЕД", "FORWARD"),
    "rev": ("НАЗАД", "REVERSE"),
    "stop": ("СТОП", "STOP"),
    "coast": ("Слободно запирање", "Coast stop"),
    "jog": ("JOG", "JOG"),
    "reset": ("Ресет на грешка", "Fault reset"),
    "set_hz": ("Зададена брзина", "Speed setpoint"),
    "apply": ("Примени", "Apply"),
    "pc_control": ("PC управување", "PC control"),
    "pc_on": ("PC управува", "PC in control"),
    "pc_off_hint": ("Командите се од %s. Вклучи PC управување за старт/стоп од тука.",
                    "Commands come from %s. Turn on PC control to start/stop from here."),
    "pc_enable": ("Вклучи PC управување", "Enable PC control"),
    "pc_disable": ("Врати на %s", "Back to %s"),
    "pc_confirm": ("PC управување ќе ги смени:\n\n  P0-02 Command source → 2 (комуникација)\n"
                   "  P0-03 Frequency source → 9 (комуникација)\n  PD-04 Comm timeout → %.1f s (само RAM)\n\n"
                   "Ако врската падне подолго од %.1f s, фреквентниот запира со Err16.\n"
                   "Панелот повеќе нема да стартува додека не вратиш.",
                   "PC control will change:\n\n  P0-02 Command source → 2 (communication)\n"
                   "  P0-03 Frequency source → 9 (communication)\n  PD-04 Comm timeout → %.1f s (RAM only)\n\n"
                   "If the link drops for longer than %.1f s, the drive stops with Err16.\n"
                   "The keypad will not start the motor until you switch back."),
    "src_panel": ("панел", "keypad"),
    "src_terminal": ("терминали", "terminals"),
    "src_comm": ("комуникација", "communication"),
    "esc_stop": ("Esc = СТОП", "Esc = STOP"),
    # monitoring
    "out_freq": ("Излезна фреквенција", "Output frequency"),
    "of_max": ("од %s Hz макс.", "of %s Hz max"),
    "setpoint": ("зададено", "setpoint"),
    "trend": ("Тренд", "Trend"),
    "io": ("Влезови / излези", "Inputs / outputs"),
    "all_live": ("Сите мерења", "All measurements"),
    "counters": ("Броила", "Counters"),
    "run_hours": ("Работни часови", "Running hours"),
    "on_hours": ("Часови вклучен", "Power-on hours"),
    "energy": ("Потрошена енергија", "Energy used"),
    "last_faults": ("Последни грешки", "Last faults"),
    "motor_speed": ("Брзина на мотор", "Motor speed"),
    "kpi_current": ("Излезна струја", "Output current"),
    "kpi_voltage": ("Излезен напон", "Output voltage"),
    "kpi_bus": ("DC шина", "DC bus"),
    "kpi_power": ("Моќност", "Power"),
    "kpi_torque": ("Момент", "Torque"),
    "kpi_speed": ("Брзина ≈", "Speed ≈"),
    "kpi_temp": ("IGBT модул", "IGBT module"),
    "kpi_set": ("Зададено", "Setpoint"),
    "approx": ("≈", "≈"),
    "fault_banner": ("ГРЕШКА %s — %s", "FAULT %s — %s"),
    "rec_tip": ("Снимај сè што се чита од фреквентниот — само во меморија, додека си поврзан.\n"
                "Пак клик = пауза. Следниот клик продолжува во истата снимка (паузата е обележана).\n"
                "„Зачувај како…“ ја запишува во датотека; со „Прекини“ снимката се брише.",
                "Record everything read from the drive — in memory only, while connected.\n"
                "Click again = pause. The next click continues the same recording (the pause is marked).\n"
                "“Save as…” writes it to a file; “Disconnect” throws it away."),
    "rec_save": ("Зачувај како…", "Save as…"),
    "rec_save_tip": ("Зачувај ја снимката од оваа сесија во една CSV датотека (%s, %d записи)",
                     "Save this session's recording to one CSV file (%s, %d samples)"),
    "rec_save_none": ("Нема снимено ништо — притисни REC", "Nothing recorded yet — press REC"),
    "rec_save_title": ("Зачувај снимка", "Save recording"),
    "rec_saved": ("Снимката е зачувана: %s", "Recording saved: %s"),
    "rec_save_failed": ("Снимката не е зачувана: %s", "Recording not saved: %s"),
    "rec_title": ("Снимка", "Recording"),
    "rec_unsaved_q": ("Снимката од оваа сесија (%s, %d записи) не е зачувана.\n\n"
                      "По прекинувањето се брише.",
                      "This session's recording (%s, %d samples) is not saved.\n\n"
                      "It is thrown away when you disconnect."),
    "rec_discard": ("Избриши ја", "Throw it away"),
    "rec_open": ("Отвори…", "Open…"),
    "save_profile": ("Зачувај профил", "Save profile"),
    "temp_bad": ("сензор? (сурово %s)", "sensor? (raw %s)"),
    "temp_bad_tip": ("Фреквентниот враќа неможна температура — обично прекинат или откачен термистор на "
                     "ладилникот. Тогаш и вентилаторот што се пали по температура не тргнува.",
                     "The drive reports an impossible temperature — usually an open or unplugged heatsink "
                     "thermistor. A fan switched by temperature then never starts either."),
    "save_profile_tip": ("Ги чита сите параметри од фреквентниот и ги зачувува под име — исто како „Прочитај“",
                         "Reads every parameter from the drive and saves them under a name — same as “Read”"),
    "print_btn": ("Печати", "Print"),
    "print_tip": ("Печати ги параметрите што се различни од фабричките: вредност, фабричка и опис",
                  "Print the parameters that differ from factory: value, factory value and description"),
    "print_title": ("Параметри различни од фабричките", "Parameters that differ from factory"),
    "sheet_title": ("Параметри:", "Parameters:"),
    "sheet_param": ("Параметар", "Parameter"),
    "sheet_factory": ("Фабрички", "Default"),
    "sheet_set": ("Подесено", "Set"),
    "sheet_desc": ("Опис", "Description"),
    "print_pick_title": ("Ливче со параметри", "Parameter slip"),
    "print_pick_info": ("Параметрите што се различни од фабричките. Отштиклирај ги оние што не треба на ливчето "
                        "(за вратичката на орманот) — се печати мало, горе на страницата, со линија за сечење.",
                        "The parameters that differ from factory. Untick what does not belong on the slip (for the "
                        "cabinet door) — it prints small, at the top of the page, with a line to cut along."),
    "print_go": ("Преглед и печати", "Preview and print"),
    "pick_all": ("Сите", "All"),
    "pick_p022": ("само P0-22 ја помести децималата — никој не го менувал",
                  "only P0-22 moved the decimal point — nobody changed it"),
    "pick_always": ("фабричкото зависи од моделот", "factory value depends on the model"),
    "pick_none": ("Ниеден", "None"),
    "print_none": ("Сите прочитани параметри се на фабричка вредност.", "Every parameter read is at its factory value."),
    "print_foot": ("%d параметри различни од фабричките · UVFD %s · %s",
                   "%d parameters differ from factory · UVFD %s · %s"),
    "print_profile": ("Профил: %s", "Profile: %s"),
    "p022_warn": ("P0-22 ја менува децималата на СИТЕ фреквенции во фреквентниот — истиот број значи друго:\n"
                  "50.00 Hz (P0-22 = 2) станува 500.0 Hz (P0-22 = 1), и обратно.\n\n"
                  "Веднаш потоа провери ги и поправи ги P0-10, P0-12, P0-14, P1-04, P0-08 и другите Hz параметри.\n\n"
                  "Да се запише P0-22?",
                  "P0-22 moves the decimal point of EVERY frequency in the drive — the same number means "
                  "something else:\n50.00 Hz (P0-22 = 2) becomes 500.0 Hz (P0-22 = 1), and back.\n\n"
                  "Right after, check and correct P0-10, P0-12, P0-14, P1-04, P0-08 and the other Hz parameters."
                  "\n\nWrite P0-22?"),
    "rec_open_tip": ("Отвори зачувана снимка (CSV) и разгледај ја", "Open a saved recording (CSV) and look through it"),
    "rec_open_menu": ("Отвори снимка…", "Open recording…"),
    "rec_open_title": ("Отвори снимка", "Open recording"),
    "rec_open_failed": ("Ова не е снимка од UVFD или не може да се прочита:\n%s", "Not a UVFD recording, or it cannot be read:\n%s"),
    "rec_view_title": ("Снимка — %s", "Recording — %s"),
    "rec_series": ("Мерења", "Measurements"),
    "rec_events": ("Настани", "Events"),
    "rec_show_params": ("Покажи и параметри", "Show parameters too"),
    "rec_hint": ("Тркалце = зум · влечи = помести · двоен клик = цела снимка · клик на настан = оди таму",
                 "Wheel = zoom · drag = move · double-click = whole recording · click an event = go there"),
    "rec_full": ("Цела снимка", "Whole recording"),
    "rec_folder": ("Покажи во папка", "Show in folder"),
    "rec_open_other": ("Отвори друга…", "Open another…"),
    "rec_pause": ("пауза", "pause"),
    "rec_fault_col": ("Грешка (број)", "Fault (number)"),
    "rec_empty": ("Во снимката нема записи.", "The recording has no samples."),
    "rec_started": ("Снимањето почна (само во меморија)", "Recording started (memory only)"),
    "rec_paused": ("Снимањето е паузирано — %s снимено; REC продолжува, „Зачувај како…“ ја зачувува",
                   "Recording paused — %s recorded; REC continues, “Save as…” saves it"),
    # basics
    "basics": ("Основни подесувања", "Basic settings"),
    "write": ("Запиши", "Write"),
    "written": ("Запишано %s = %s", "Written %s = %s"),
    "write_failed": ("%s не е запишан: %s", "%s not written: %s"),
    # setup dialog
    "setup_title": ("Подесувања на фреквентниот", "Drive settings"),
    "search": ("Пребарај параметар, код или опис…", "Search parameter, code or description…"),
    "search_sets": ("Пребарај профил, клиент, BIOS…", "Search set, customer, BIOS…"),
    "cat_all": ("Сите параметри", "All parameters"),
    "cat_changed": ("Изменети од фабрички", "Changed from factory"),
    "cat_bios": ("BIOS разлики", "BIOS differences"),
    "col_code": ("Код", "Code"),
    "col_name": ("Параметар", "Parameter"),
    "col_value": ("Вредност", "Value"),
    "col_unit": ("Ед.", "Unit"),
    "col_factory": ("Фабрички", "Factory"),
    "read_group": ("Прочитај", "Read"),
    "read_all": ("Прочитај", "Read"),
    "read_all_tip": ("Ги чита сите параметри од фреквентниот; различните од фабричките се обележуваат со жолто "
                     "(и бројот по групи лево)",
                     "Reads every parameter from the drive; those that differ from factory turn amber (counted per "
                     "group on the left)"),
    "save_profile_title": ("Зачувај профил", "Save profile"),
    "profile_filter": ("UVFD профил (*.json)", "UVFD profile (*.json)"),
    "default_btn": ("Запомни како фабрички", "Remember as factory"),
    "default_tip": ("Сегашните вредности на фреквентниот стануваат „фабрички“ за неговиот BIOS — со нив се "
                    "споредува, жолтото и печатењето",
                    "The drive's current values become the factory values of its BIOS — the reference for amber "
                    "and the print"),
    "default_warn": ("ВНИМАНИЕ — сите сегашни вредности на овој фреквентен ќе се земат како ФАБРИЧКИ за BIOS %s.\n\n"
                     "Точно е само ако фреквентниот сега навистина е на фабрички (нов од кутија или по ресет на "
                     "фабрички) и ништо уште не е менувано.\n\n"
                     "Од тогаш жолтото, „Изменети од фабрички“ и печатењето споредуваат со нив, а BIOS знаењето "
                     "оди и во следната верзија на UVFD.\n\nДа се запомнат?",
                     "WARNING — every current value of this drive becomes the FACTORY value of BIOS %s.\n\n"
                     "That is right only if the drive is really at factory now (new from the box or after a "
                     "factory reset) and nothing has been changed yet.\n\n"
                     "From then on amber, “Changed from factory” and the print compare with them, and the BIOS "
                     "knowledge goes into the next UVFD version too.\n\nRemember them?"),
    "default_yes": ("Запомни", "Remember"),
    "default_done": ("✓ %d вредности запомнети како фабрички за BIOS %s", "✓ %d values remembered as factory of BIOS %s"),
    "default_demo": ("ДЕМО — не се запишува", "DEMO — not recorded"),
    "reading": ("Се чита %s…", "Reading %s…"),
    "set_factory": ("Фабричка вредност", "Factory value"),
    "range": ("Опсег", "Range"),
    "options": ("Опции", "Options"),
    "description": ("Опис", "Description"),
    "address_lbl": ("Адреса", "Address"),
    "flag_ro": ("само читање", "read only"),
    "flag_stop": ("се менува само кога е запрен", "change only when stopped"),
    "flag_model": ("зависи од моделот", "depends on drive size"),
    "no_name": ("(без име во упатството)", "(no name in the manual)"),
    "unknown_param": ("(непознат параметар)", "(unknown parameter)"),
    "why_missing_bios": ("Го нема во BIOS %s.", "Not present in BIOS %s."),
    "no_messages": ("Нема активни пораки", "No active messages"),
    "why_absent": ("Овој фреквентен го нема параметарот (не одговори при читање).", "This drive does not have the parameter (no answer when read)."),
    "why_running": ("Се менува само кога моторот е запрен.", "Can only be changed while the motor is stopped."),
    "why_offline": ("Поврзи се со фреквентен за да запишуваш.", "Connect to a drive to write."),
    "only_stopped": ("само при стоп", "stopped only"),
    "col_status": ("Статус", "Status"),
    "b_write": ("Запис", "Write"),
    "b_model": ("Модел", "Model"),
    "b_comm": ("Комуникација", "Communication"),
    "b_ro": ("Само читање", "Read only"),
    "b_absent": ("Го нема", "Absent"),
    "value_lbl": ("вредност %s", "value %s"),
    "flag_unknown": ("непознат параметар — го има само на оваа BIOS верзија", "unknown parameter — only this BIOS has it"),
    "no_selection": ("Избери параметар од листата", "Pick a parameter from the list"),
    "not_read": ("не е прочитано", "not read"),
    "changed": ("изменето", "changed"),
    "bios_added": ("✚ ново", "✚ new"),
    "bios_missing": ("— нема", "— absent"),
    "bios_factory": ("фабр. %s", "fact. %s"),
    "comm_warn": ("Менувањето на %s ја менува самата врска — по запишување ќе треба одново да се поврзеш. Продолжи?",
                  "Changing %s changes the link itself — you will have to reconnect after writing. Continue?"),
    "running_warn": ("Моторот работи. Овој параметар се менува само кога е запрен.",
                     "The motor is running. This parameter can only be changed when stopped."),
    # read / load
    "snap_name_title": ("Зачувај ги параметрите", "Save the parameters"),
    "snap_name": ("Име", "Name"),
    "snap_brand": ("Бренд", "Brand"),
    "snap_note": ("Белешка (клиент, машина…)", "Note (customer, machine…)"),
    "snap_saved": ("Зачувано: %s (%d параметри)", "Saved: %s (%d parameters)"),
    "read_progress": ("Се читаат параметрите…", "Reading parameters…"),
    "load_title": ("Вчитај — зачувани профили", "Load — saved parameter sets"),
    "compare": ("Спореди со фреквентниот", "Compare with drive"),
    "write_selected": ("Запиши ги избраните", "Write selected"),
    "delete": ("Избриши", "Delete"),
    "export_csv": ("CSV", "CSV"),
    "import_vfdtool": ("Увези од VFDTool", "Import from VFDTool"),
    "col_drive": ("Во фреквентниот", "In the drive"),
    "col_saved": ("Во профилот", "In the set"),
    "col_action": ("Што ќе се случи", "What happens"),
    "act_write": ("ќе се запише", "will be written"),
    "act_skip_model": ("зависи од моделот — означи рачно", "depends on drive size — tick by hand"),
    "act_skip_comm": ("комуникација — не се менува", "communication — not changed"),
    "act_skip_ro": ("само читање", "read only"),
    "act_skip_absent": ("го нема на овој фреквентен", "this drive does not have it"),
    "no_diff": ("Нема разлики — фреквентниот веќе ги има овие вредности.", "No differences — the drive already holds these values."),
    "diff_count": ("%d разлики, %d избрани", "%d differences, %d selected"),
    "bios_mismatch": ("Профилот е од BIOS %s, а фреквентниот е BIOS %s. Провери ги разликите внимателно.",
                      "The set is from BIOS %s, the drive is BIOS %s. Check the differences carefully."),
    "write_report": ("Запишани: %d   Исти: %d   Одбиени: %d", "Written: %d   Same: %d   Refused: %d"),
    "need_stop": ("Запри го моторот пред запишување.", "Stop the motor before writing."),
    "delete_confirm": ("Да го избришам „%s“? (оди во data\\snapshots\\korpa)", "Delete “%s”? (goes to data\\snapshots\\korpa)"),
    # BIOS window
    "bios_info": ("Секоја BIOS верзија што некогаш е поврзана. Основната е референца — за другите се чуваат само разликите "
                  "(параметри што ги има/нема и различни фабрички вредности). Тие се гледаат во Подесувања како посебна колона.",
                  "Every BIOS version ever connected. The base is the reference — for the others only the differences are kept "
                  "(registers present/absent and different factory values). They show in Settings as their own column."),
    "set_base": ("Постави како основна", "Make it the base"),
    "capture_factory": ("Фабричко снимање", "Capture factory"),
    "capture_factory_tip": ("Фреквентниот е СЕГА на фабрички вредности — запомни ги како фабрички за оваа BIOS верзија",
                            "The drive is RIGHT NOW at factory values — remember them as factory for this BIOS"),
    "capture_confirm": ("Сигурен си дека фреквентниот е ресетиран на фабрички (PP-01)? Тие вредности ќе станат фабрички за BIOS %s.",
                        "Sure the drive is reset to factory (PP-01)? These values become the factory values of BIOS %s."),
    "col_version": ("Верзија", "Version"),
    "col_models": ("Модели", "Models"),
    "col_seen": ("Виден", "Seen"),
    "col_scan": ("Скенирано", "Scanned"),
    "col_diffs": ("Разлики", "Differences"),
    "never": ("не", "no"),
    "scan_done": ("BIOS %s скениран: %d регистри, %d разлики од основната.", "BIOS %s scanned: %d registers, %d differences from the base."),
    # generic
    "close": ("Затвори", "Close"),
    "cancel": ("Откажи", "Cancel"),
    "ok": ("Во ред", "OK"),
    "save": ("Зачувај", "Save"),
    "yes": ("Да", "Yes"),
    "no": ("Не", "No"),
    "error": ("Грешка", "Error"),
    "busy": ("Друга работа е во тек на кабелот — почекај.", "Another job is using the cable — wait."),
    "connect_first": ("Прво поврзи се со фреквентен.", "Connect to a drive first."),
    "pc_restore_q": ("PC управувањето на овој фреквентен го вклучи UVFD.\n\n"
                     "Пред да прекинеш, да го вратам претходниот режим?\n\n"
                     "   Команди (P0-02):  %s\n   Брзина (P0-03):  %s",
                     "UVFD turned PC control on for this drive.\n\n"
                     "Restore the previous mode before disconnecting?\n\n"
                     "   Commands (P0-02):  %s\n   Speed (P0-03):  %s"),
    "pc_restore_q_run": ("\n\nМоторот работи - прво ќе го запрам.", "\n\nThe motor is running - it will be stopped first."),
    "pc_restore_yes": ("Врати и прекини", "Restore and disconnect"),
    "pc_restore_no": ("Прекини, остави PC", "Disconnect, keep PC"),
    "waiting_stop": ("Чекам моторот да запре…", "Waiting for the motor to stop…"),
    "stop_timeout": ("Моторот не запре - врската останува, режимот не е вратен.",
                     "The motor did not stop - still connected, the mode was not restored."),
    "pc_restored": ("Вратено: P0-02 = %s, P0-03 = %s", "Restored: P0-02 = %s, P0-03 = %s"),
    "exit_running": ("Моторот работи под PC управување.", "The motor is running under PC control."),
    "exit_stop": ("Запри и излези", "Stop and exit"),
    "exit_leave": ("Излези, нека работи", "Exit, keep running"),
    "about": ("За UVFD", "About UVFD"),
    "check_updates": ("Провери за нова верзија", "Check for updates"),
    "no_update": ("Ова е најновата верзија (%s).", "This is the latest version (%s)."),
    "update_title": ("Нова верзија %s", "New version %s"),
    "update_now": ("Ажурирај сега", "Update now"),
    "update_later": ("Подоцна", "Later"),
    "update_source": ("Пуштено од изворен код — ажурирај со git pull.", "Running from source — update with git pull."),
    "update_readonly": ("Во папката на програмата не смее да се запишува. Премести ја (пр. C:\\UVFD).",
                        "The program folder is read-only. Move it (e.g. C:\\UVFD)."),
    "update_failed": ("Ажурирањето не успеа: %s", "The update failed: %s"),
    "downloading": ("Се симнува… %d%%", "Downloading… %d%%"),
    "prev_update_failed": ("Претходното ажурирање не успеа — работи старата верзија.", "The previous update failed — the old version is running."),
    "comm_timeout_lbl": ("Стоп при губење врска (PD-04)", "Stop on link loss (PD-04)"),
    "seconds": ("с", "s"),
    "prefs": ("Поставки", "Preferences"),
}


def set_lang(lang: str) -> None:
    global _lang
    _lang = "en" if lang == "en" else "mk"


def lang() -> str:
    return _lang


def tr(key: str, *args) -> str:
    pair = T.get(key)
    if pair is None:
        return key
    s = pair[0] if _lang == "mk" else pair[1]
    return s % args if args else s
