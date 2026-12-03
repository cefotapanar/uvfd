# -*- coding: utf-8 -*-
"""
Version of UVFD.

New version: raise VERSION, write CHANGES (newest first), then
`python build.py --release`. Every running UVFD sees the new GitHub release
and offers the update.
"""

VERSION = "1.7.0"

#: GitHub repository the updater reads releases from (must be public).
REPO = "cefotapanar/uvfd"

#: Shown in the "New version" window of OLDER installations. Newest first;
#: earlier entries keep their version tag, so a jump over several versions
#: still shows everything.
CHANGES = {
    "mk": [
        "Подесувања: при отворање ги читаат сите параметри; едно копче „Прочитај“ (сè). Различните од "
        "фабричките се жолти, а лево секоја група покажува колку има. Копчето „Прочитај“ од главниот екран го нема.",
        "„Зачувај профил“ е класичен „Зачувај како…“: ја гледаш папката и датотеките (стандардно "
        "data\\snapshots). Профилот потоа е во „Профили“, и кога е зачуван во друга папка.",
        "Ново: „Запомни како фабрички“ (со предупредување): сегашните вредности на фреквентниот стануваат "
        "фабрички за неговиот BIOS — со нив се споредуваат жолтото, „Изменети од фабрички“ и печатењето. "
        "Правилно само кога фреквентниот е навистина на фабрички (нов од кутија или по ресет).",
        "Фабрички ресет: по ресетот UVFD проверува дали параметрите навистина се смениле. Ако не (WSTG600 нема "
        "ресет преку кабел во упатството), јавува дека НЕ се извршил и кажува како од тастатура: PP-01 = 1.",
        "(1.6.3) Ливчето ги има и параметрите на моторот (P1-01…P1-05), носачот и рампите (P0-15, P0-17, P0-18) — "
        "нивната фабричка вредност зависи од моделот, па порано не се ни појавуваа.",
        "(1.6.3) Вредностите што ги помести само P0-22 = 1 (на пр. 5.00 Hz сега 50.0 Hz — никој не ги менувал) се "
        "обележани во изборот за печатење и стандардно не се штиклирани.",
        "(1.6.2) „Печати“ сега прави мало ливче за вратичката на орманот (околу 12 cm широко, горе на страницата, "
        "со линија за сечење): „Параметри:“ и табела Параметар | Фабрички | Подесено | Опис. Пред печатење "
        "се отштиклира што не треба на ливчето. Порано излегуваа десетици страни.",
        "(1.6.1) Поправено: „Брзина ≈“ на фреквентни со P0-22 = 1 (0.1 Hz) покажуваше 10 пати повеќе вртежи "
        "(105840 наместо 10584 rpm). Вретеното и P1-05 беа во ред — грешката беше само на екранот.",
        "(1.6.1) Температурата горе („IGBT модул“) сега е од P7-07. U0-11, што упатството го вика температура на "
        "ладилник, кај BIOS 21 е всушност напонот на потенциометарот (AI3) — оттаму 64848 °C. Во „Сите "
        "мерења“ U0-11 се прикажува како AI3 напон, или како °C кога се совпаѓа со P7-07.",
        "(1.6.1) Излезната моќност може да е негативна (кочење, без мотор): порано се гледаше 6553.5 kW.",
        "(1.6.1) Неможна температура од сензор се прикажува како „?“ со објаснување, не како број.",
        "(1.6.0) Поправено: фреквентни со P0-22 = 1 (0.1 Hz — потребно над 320 Hz, на пр. вретено од 400 Hz). UVFD "
        "сега ги покажува и запишува сите Hz вредности во 0.1 Hz: мерења, Основни подесувања, Подесувања, "
        "Профили и снимки. Порано покажуваше 40.00 наместо 400.0, а впишано 400 запишуваше 4000.0 Hz.",
        "(1.6.0) Пред запис на P0-22 предупредува: истиот број во сите Hz параметри добива друга децимала "
        "(50.00 Hz станува 500.0 Hz), па веднаш потоа треба да се поправат P0-10, P0-12, P0-14, P1-04 …",
        "(1.6.0) Запис на повеќе граници одеднаш (P0-10, P0-12, P0-14) успева и кога се спуштаат: што фреквентниот "
        "ќе одбие затоа што друга граница е уште на патот, се пробува пак откако ќе се запишат другите.",
        "(1.6.0) Подесувања: „Зачувај профил“ — ги чита сите параметри од фреквентниот и ги зачувува под име, "
        "исто како „Прочитај“.",
        "(1.6.0) „Печати“ (во Подесувања и во Профили): параметрите различни од фабричките — поставено, фабричко "
        "и опис од упатството. Преглед пред печатење; PDF преку „Microsoft Print to PDF“.",
        "(1.5.1) „Нова верзија“ сега е напишано правилно, со македонски букви.",
        "(1.5.1) „Отвори…“ до „Зачувај како…“ (и во менито ☰): зачувана снимка се отвора во прозорец — секое мерење "
        "во своја лента со своја скала, паузите засенчени, курсор што ги чита сите вредности, листа на настани "
        "(клик = оди таму), зум со тркалце. Работи и без поврзан фреквентен.",
        "(1.5.1) REC, „Зачувај како…“ и „Отвори…“ се сега во картичката Тренд — горната лента беше претесна.",
        "(1.5.0) Црвено копче REC горе (кога си поврзан): снима сè што се чита од фреквентниот — сите мерења на секои "
        "~250 ms, командите, зададените Hz, параметрите, грешките и прекините на врската. Снимката е само во "
        "меморија. Пак REC = пауза; следниот REC продолжува во истата снимка и паузата е обележана.",
        "(1.5.0) „Зачувај како…“ ја запишува целата снимка од сесијата во една CSV датотека (стандардно во data\\recordings), "
        "со опис на секоја колона — подготвена за анализа. Со „Прекини“ снимката се брише; ако не е зачувана, "
        "прво прашува.",
        "(1.5.0) Светла тема: копчето сонце/месечина до MK/EN. Изборот се памети.",
        "(1.5.0) Старото копче „Сними“ во Трендот (пишуваше директно на диск) е заменето со REC.",
        "(1.4.0) Програмата сега ги знае BIOS верзиите 18, 21, 712 и 20000 од вистински фреквентни (со нивните "
        "скенирања) — не се прикажуваат како нови. Основна е 18, најосновната.",
        "(1.4.0) ДЕМО (симулираниот фреквентен) повеќе не се запишува во BIOS верзиите; лажната BIOS 502 од ДЕМО "
        "се брише сама.",
        "(1.3.1) Поправено: табелата со модели (за „Постави ознака“) не беше спакувана во програмата 1.3.0.",
        "(1.3.0) Копче „Фабрички“ (во Основни подесувања): вистинскиот ресет на фреквентниот преку кабелот (PP-01 на "
        "0x1F01): фабрички без моторот, со моторот (SU650) или само бришење на историјата на грешки. Пред тоа "
        "сегашните поставки се зачувуваат како профил; по ресетот UVFD сама се поврзува на 9600 · 8N2 · #1.",
        "(1.3.0) Панел „Фреквентен“ (долу десно): број на модел (P7-10), BIOS, тип G/P, напојување од DC напонот, "
        "номинален напон (P7-08), температура на IGBT модулот (P7-07) и податоците на моторот. Ознака на "
        "моделот (на пр. G600-4T45G · 45 kW) се поставува еднаш од табелата на модели (77 модели од "
        "упатствата) и потоа се гледа горе за секој фреквентен со ист број на модел.",
        "(1.2.0) „Прекини“ (и затворање на програмата): ако PC управувањето го вклучи UVFD на тој фреквентен, прашува "
        "дали да го врати претходниот режим (P0-02 и P0-03 какви што биле). Ако моторот работи, прво го запира. "
        "Ако фреквентниот веќе бил во PC режим, не прашува ништо.",
        "(1.1.2) „Пребарај фреквентен“: „Откажи“ и X среде пребарување сега го затвораат прозорецот и програмата "
        "веднаш е слободна; откажувањето се јавува мирно, не како црвена грешка.",
        "(1.1.1) Поправено: прозорецот за напредок (Скенирај BIOS, Прочитај, Пребарај фреквентен) се заглавуваше "
        "на 100% и не се затвораше ни со X. Сега се затвора сам кога ќе заврши, а X/Esc/Откажи ја прекинуваат "
        "работата и го затвораат.",
        "(1.1.0) Помош за поврзување (копче „Помош“ до „Поврзи“): ожичување, сите PD параметри што се за што и што "
        "треба да стои на фреквентниот, што е 8N2 и дека е PD-01 = 0, поставување од тастатура чекор по "
        "чекор, порти на компјутерот и листа за проверка.",
        "(1.1.0) „Пребарај фреквентен“: ги пробува сите брзини, формати и адреси 1–10. Ако не најде, кажува што е "
        "проблемот: нема никаков сигнал (жици/порта), адаптерот враќа само ехо, или брзината/форматот не се исти.",
        "(1.1.0) Врската стандардно е фабричката на фреквентните: 9600 · 8N2 · адреса 1 (PD-00=5, PD-01=0, PD-02=1). "
        "Постоечките инсталации еднаш се префрлаат на неа.",
        "(1.1.0) Листата на порти се освежува сама кога ќе се отвори.",
        "(1.0.0) Прва верзија: мониторинг во живо, старт/стоп и Hz преку RS-485, подесувања по "
        "категории со пребарување, Read/Load на сите параметри, следење на BIOS верзии.",
    ],
    "en": [
        "Settings: opening reads every parameter; one “Read” button (everything). Values that differ from factory "
        "turn amber, and each group on the left shows how many. The main screen's “Read” button is gone.",
        "“Save profile” is a classic “Save as…”: you see the folder and its files (data\\snapshots by default). "
        "The profile then shows in “Profiles”, also when saved to another folder.",
        "New: “Remember as factory” (with a warning): the drive's current values become the factory values of its "
        "BIOS — amber, “Changed from factory” and the print compare with them. Right only when the drive really "
        "is at factory (new from the box or after a reset).",
        "Factory reset: afterwards UVFD checks the parameters really changed. If not (the WSTG600 manual has no "
        "reset over the cable), it says it did NOT happen and how to do it on the keypad: PP-01 = 1.",
        "(1.6.3) The slip now also has the motor nameplate (P1-01…P1-05), the carrier and the ramps (P0-15, P0-17, "
        "P0-18) — their factory value depends on the model, so they did not show at all before.",
        "(1.6.3) Values only P0-22 = 1 moved (e.g. 5.00 Hz now reading 50.0 Hz — nobody changed them) are marked in "
        "the print picker and start unticked.",
        "(1.6.2) “Print” now makes a small slip for the cabinet door (about 12 cm wide, at the top of the page, with a "
        "line to cut along): “Parameters:” and a Parameter | Default | Set | Description table. Before printing, "
        "untick what does not belong on it. It used to print dozens of pages.",
        "(1.6.1) Fixed: “Speed ≈” on drives with P0-22 = 1 (0.1 Hz) showed ten times the rpm (105840 instead of "
        "10584). The spindle and P1-05 were fine — only the screen was wrong.",
        "(1.6.1) The temperature at the top (“IGBT module”) now comes from P7-07. U0-11, which the manual calls the "
        "heatsink temperature, is the keypad potentiometer (AI3) voltage on BIOS 21 — hence 64848 °C. In “All "
        "measurements” U0-11 shows as the AI3 voltage, or as °C when it agrees with P7-07.",
        "(1.6.1) Output power can be negative (braking, no motor): it used to show 6553.5 kW.",
        "(1.6.1) An impossible sensor temperature shows as “?” with an explanation, not as a number.",
        "(1.6.0) Fixed: drives with P0-22 = 1 (0.1 Hz — needed above 320 Hz, e.g. a 400 Hz spindle). UVFD now "
        "shows and writes every Hz value in 0.1 Hz: live values, Basic settings, Settings, Profiles and "
        "recordings. Before, it showed 40.00 instead of 400.0, and typing 400 wrote 4000.0 Hz.",
        "(1.6.0) Writing P0-22 now warns first: the same number in every Hz parameter gets another decimal point "
        "(50.00 Hz becomes 500.0 Hz), so P0-10, P0-12, P0-14, P1-04 … must be corrected right after.",
        "(1.6.0) Writing several limits at once (P0-10, P0-12, P0-14) also works when lowering them: what the drive "
        "refuses because another limit is still in the way is tried again once the others are written.",
        "(1.6.0) Settings: “Save profile” — reads every parameter from the drive and saves them under a name, the "
        "same as “Read”.",
        "(1.6.0) “Print” (in Settings and in Profiles): the parameters that differ from factory — set value, factory "
        "value and the manual's description. Print preview first; PDF through “Microsoft Print to PDF”.",
        "(1.5.1) “Нова верзија” (new version) is now spelled correctly, with Macedonian letters.",
        "(1.5.1) “Open…” next to “Save as…” (and in the ☰ menu): a saved recording opens in a window — every "
        "measurement in its own lane on its own scale, pauses shaded, a cursor that reads every value, the event "
        "list (click = go there), wheel zoom. Works without a drive connected.",
        "(1.5.1) REC, “Save as…” and “Open…” now sit in the Trend card — the top bar was too narrow.",
        "(1.5.0) Red REC button at the top (while connected): records everything read from the drive — every "
        "measurement each ~250 ms, the commands, the Hz setpoint, parameters, faults and link drops. The "
        "recording lives in memory only. REC again = pause; the next REC continues the same recording, the "
        "pause is marked.",
        "(1.5.0) “Save as…” writes the whole session's recording to one CSV file (data\\recordings by default), with "
        "every column described — ready for analysis. “Disconnect” throws it away; if it is not saved, it "
        "asks first.",
        "(1.5.0) Light theme: the sun/moon button next to MK/EN. The choice is remembered.",
        "(1.5.0) The old “Record” button in Trend (it wrote straight to disk) is replaced by REC.",
        "(1.4.0) The program now knows BIOS versions 18, 21, 712 and 20000 from real drives (with their scans) — "
        "they no longer show as new. The base is 18, the most basic one.",
        "(1.4.0) DEMO (the simulated drive) is no longer recorded as a BIOS version; the fake BIOS 502 from DEMO "
        "is removed automatically.",
        "(1.3.1) Fixed: the model table (for “Set label”) was not packed into the 1.3.0 program.",
        "(1.3.0) “Factory” button (in Basic settings): the drive's own reset over the cable (PP-01 at 0x1F01): factory "
        "without the motor, with the motor (SU650) or only clearing the fault history. The current settings are "
        "saved as a profile first; afterwards UVFD reconnects at 9600 · 8N2 · #1.",
        "(1.3.0) “Drive” panel (bottom right): model number (P7-10), BIOS, G/P type, supply from the DC bus, rated "
        "voltage (P7-08), IGBT module temperature (P7-07) and the motor data. A model label (e.g. G600-4T45G · "
        "45 kW) is set once from the model table (77 models from the manuals) and then shown at the top for "
        "every drive with the same model number.",
        "(1.2.0) “Disconnect” (and closing the program): if UVFD turned PC control on for that drive, it asks whether "
        "to restore the previous mode (P0-02 and P0-03 as they were), stopping the motor first if it runs. "
        "If the drive was already in PC mode, nothing is asked.",
        "(1.1.2) “Find drive”: Cancel and X during a search now close the window and free the program at once; "
        "a cancel is reported quietly, not as a red error.",
        "(1.1.1) Fixed: the progress window (Scan BIOS, Read, Find drive) stuck at 100% and could not be closed, "
        "not even with X. It now closes by itself when done, and X/Esc/Cancel stop the job and close it.",
        "(1.1.0) Connection help (“Help” next to “Connect”): wiring, every PD parameter and what the "
        "drive must hold, what 8N2 is (PD-01 = 0), keypad steps, the computer's ports and a checklist.",
        "(1.1.0) “Find drive”: tries every baud, format and address 1–10; if nothing answers it says why "
        "(no signal at all, adapter echo only, or baud/format mismatch).",
        "(1.1.0) The link defaults to the drives' factory setting: 9600 · 8N2 · address 1. Existing "
        "installations switch to it once.",
        "(1.1.0) The port list refreshes itself when opened.",
        "(1.0.0) First version: live monitoring, start/stop and Hz over RS-485, settings by "
        "category with search, Read/Load of all parameters, BIOS version tracking.",
    ],
}
