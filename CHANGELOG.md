**English** · [Русский](#русский)

# Changelog

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions: [SemVer](https://semver.org/).
Detailed development history with measurements: [DEVLOG.md](DEVLOG.md).
Each version is described in English first, then in Russian.

## [Unreleased]

## [1.2.0] — 2026-12-22

### English

#### Added
- **Try several modes on one file and compare.** A result made with other settings no longer runs into "already compressed"
  and doesn't replace the previous one: it is saved next to it, with the settings in the name. The first result is still
  `clip.mp4`, the next ones are `clip_x265_high.mp4`, `clip_nvenc_av1_balanced.mp4` and so on (speed and audio are added only
  if they aren't the default ones).
- A **Compress again** button on finished, skipped, queued and running files: it queues the same file with the current
  settings as a new row, right under the old one.
- Each row shows what the file is compressed with: mode and quality. The same goes for the history and the
  *Replace originals* window.
- Several variants of one file survive **Stop** and a restart of the program: each row remembers the mode, quality, speed and audio
  it was queued with, shows them ("Own settings: …"), and is compressed with them later, whatever is selected on the left. If a
  file has only one row, it takes the current settings, as before: wrong mode → *Stop* → another mode → *Compress all*.

#### Changed
- **Skip already compressed files** now means "compressed with the same settings": mode, quality, speed and audio. With the option
  off, only the result with these very settings is replaced.
- Adding or dropping a file that is queued, being compressed or finished adds a new row. If it is still waiting to be started,
  its row is shown, as before.
- *Replace originals* lists every result of an original, and only one of them can be ticked. After the replacement the others are
  marked and not offered. *Tick those without warnings* leaves such files for you to choose.
- The total in the history counts a file with several results once.

### Русский

#### Добавлено
- **Один файл можно сжать разными режимами и сравнить.** Результат с другими настройками больше не упирается в «уже был сжат» и не
  заменяет прежний: он ложится рядом, с настройками в имени. Первый результат, как и раньше, `clip.mp4`, следующие —
  `clip_x265_high.mp4`, `clip_nvenc_av1_balanced.mp4` и так далее (скорость и звук дописываются, только если они не обычные).
- Кнопка **«Сжать ещё раз»** у готовых, пропущенных, стоящих в очереди и сжимающихся файлов: ставит тот же файл с текущими
  настройками новой строкой, сразу под прежней.
- В строке видно, чем сжат файл: режим и качество. То же в истории и в окне «Заменить оригиналы».
- Несколько вариантов одного файла переживают **«Стоп»** и перезапуск программы: каждая строка помнит режим, качество, скорость и
  звук, с которыми её поставили в очередь, показывает их («Свои настройки: …») и потом сжимается с ними, что бы ни было выбрано
  слева. Если строка у файла одна, она, как и раньше, берёт текущие настройки: не тот режим → «Стоп» → другой режим → «Сжать всё».

#### Изменено
- **«Пропускать уже сжатые»** теперь значит «сжатые с такими же настройками»: режим, качество, скорость и звук. Если настройка
  выключена, заменяется только результат с этими же настройками.
- Если добавить или перетащить файл, который уже в очереди, сжимается или готов, появится новая строка. Если он ещё ждёт
  запуска, показывается его строка, как раньше.
- В окне «Заменить оригиналы» видны все результаты одного оригинала, отметить можно только один. После замены остальные помечены и
  не предлагаются. «Отметить без предупреждений» такие файлы не трогает: выбираешь сам.
- В итоге истории файл с несколькими результатами считается один раз.

## [1.1.0] — 2026-12-22

### English

#### Added
- A **Compress** button on every waiting file in the list: it compresses only that file, with the current settings. Press it on
  several files and they run in the order you pressed; while something is being compressed, a file waits behind the current one.
  After a failed or stopped Test the row has both *Retry* (the Test again) and *Compress*. *Compress all* and *Test* work as before.
- Drag and drop now answers. While files are over the window, the whole window is highlighted; after the drop you see at
  once that they were taken, and then how many were added, how many are already in the list and what could not be added and why
  (a folder without videos, a file that is not a video).
- New files are scrolled into view and highlighted for a moment, also when they are added with the buttons or by path. If the
  file is already in the list, its row is shown.

#### Changed
- One path that can't be read no longer stops the rest of the files being added together with it.

### Русский

#### Добавлено
- Кнопка **«Сжать»** у каждого ждущего файла в списке: сжимает только его, с текущими настройками. Нажмёшь у нескольких —
  пойдут в порядке нажатия; если что-то уже сжимается, файл встанет за текущим. После неудачного или остановленного «Теста»
  в строке есть и «Повторить» (снова «Тест»), и «Сжать». «Сжать всё» и «Тест» работают как раньше.
- Окно отвечает на перетаскивание. Пока файлы над окном, оно целиком подсвечено; после сброса сразу видно, что файлы
  приняты, а затем — сколько добавлено, сколько уже было в списке и что добавить не удалось и почему (папка без видео, файл —
  не видео).
- Список прокручивается к новым файлам, и они на пару секунд подсвечиваются — в том числе когда добавляешь кнопками или
  по пути. Если файл уже есть в списке, показывается его строка.

#### Изменено
- Один путь, который не удалось прочитать, больше не мешает добавить остальные файлы вместе с ним.

## [1.0.2] — 2026-12-09

### English

#### Added
- A third audio option in the settings: "For home theater (Dolby)". Multichannel AAC often reaches a receiver as plain
  stereo over the TV's ARC or optical, while AC3 is understood by any receiver. In this mode the tracks that would go to AAC
  (DTS, TrueHD, PCM and the like) become AC3 640 kbit/s if they have 3 to 6 channels; tracks with more than 6 channels
  (7.1) are mixed down to AC3 5.1, because FFmpeg's E-AC3 encoder also stops at 5.1. Mono and stereo tracks still go to AAC.
  Tracks that are copied (AAC, AC3, E-AC3, FLAC...) are still copied as they are. The job gets a note with the format each
  track became. The default ("Copy losslessly") does not change.

#### Changed
- The note about a re-encoded audio track now says why more precisely: MP4 can hold DTS or TrueHD, but most players can't
  play them from MP4.

### Русский

#### Добавлено
- Третий вариант звука в настройках: «Для домашнего кинотеатра (Dolby)». Многоканальный AAC через ARC телевизора или оптику
  часто доходит до ресивера как обычное стерео, а AC3 понимает любой ресивер. В этом режиме дорожки, которые пережимались бы
  в AAC (DTS, TrueHD, PCM и т.п.), становятся AC3 640 кбит/с, если в них от 3 до 6 каналов; дорожки больше чем на 6 каналов
  (7.1) сводятся в AC3 5.1, потому что кодировщик E-AC3 в FFmpeg тоже умеет только до 5.1. Моно и стерео по-прежнему идут
  в AAC. Копируемые дорожки (AAC, AC3, E-AC3, FLAC…) копируются как есть. У задачи появляется пометка, в какой формат
  пережата каждая дорожка. По умолчанию («Копировать без потерь») ничего не меняется.

#### Изменено
- Пометка о пережатой звуковой дорожке точнее объясняет причину: записать DTS или TrueHD в MP4 можно, но почти ничего
  не играет их из MP4.

## [1.0.1] — 2026-12-09

### English

#### Changed
- Audio is decided track by track. A track MP4 can hold as it is (AAC, AC3, E-AC3, FLAC, Opus, MP3, ALAC) is copied without
  changes; only a track MP4 can't hold (DTS, TrueHD, PCM and the like) is re-encoded to AAC, and the job gets a note saying
  which track and why. Before, one such track made every audio track go to AAC. Audio set to "AAC" in the settings still
  re-encodes everything.

#### Fixed
- Names of audio and subtitle tracks (for example "Director's commentary") are kept in the result: they are written as the
  MP4 track (handler) name, the one players and tools read. Languages and the default / forced flags stay as before.

### Русский

#### Изменено
- Звук решается по каждой дорожке отдельно. Дорожка, которую MP4 принимает как есть (AAC, AC3, E-AC3, FLAC, Opus, MP3, ALAC),
  копируется без изменений; в AAC пережимается только дорожка, которую MP4 не принимает (DTS, TrueHD, PCM и т.п.), и у задачи
  появляется пометка — какая дорожка и почему. Раньше одна такая дорожка заставляла пережать в AAC весь звук. Если в настройках
  звук «AAC», пережимается всё, как и раньше.

#### Исправлено
- Названия звуковых дорожек и субтитров (например, «Комментарии режиссёра») сохраняются в результате: они записываются
  как имя дорожки MP4 (handler), которое читают плееры и программы. Языки и флаги «по умолчанию» / «принудительные» — как раньше.

## [1.0.0] — 2026-12-02

### English

**First stable release.** The 1.0 criteria are met (two weeks after 0.9.5 without a reported critical bug, automated tests on
every build, untested modes marked *experimental*, a working built-in update). Before the release four independent reviews went
through the whole program; everything they found is fixed below, with new automated tests for each data-safety case.

#### Fixed — your files
- An existing file in the output folder is treated as an earlier result only if both the original and that file match what
  was recorded after compression. Before, a different video with the same name (for example, a camera card reusing
  `GH010001.MP4`) could be skipped as "already compressed" or overwritten. Now it gets a free name `name (2).mp4`; finished
  results never overwrite a file that is not ours. Results of older versions and FAT32 drives after a daylight-saving change are still recognised.
- Recovery after an interrupted replacement across two drives checks the copied file (size and SHA-256) before using it and
  removes the compressed file only after the copy in the original's place is verified.
- Replacement checks a result's real length even when the original has no duration in its header and no audio.
- A running compression can no longer overwrite a file that a replacement has just put in place.
- If the original changes while it is being compressed, the job ends with an error instead of a "done" result.
- A Test's VMAF is used only for the same file it was made on.
- A result noticeably shorter than the original (damaged or incomplete source) gets a note.
- History is written in order and flushed to disk, so a power cut doesn't lose the last change.
- Leftover temporary files of an interrupted replacement are no longer offered as sources; a chosen output folder named
  `compressed` is never removed.

#### Fixed — compression
- Videos with no duration in the header (browser recordings, joined TS files): the duration is measured in the background;
  the Test forecast and the progress are correct, or the forecast is shown as unknown.
- RGB sources (some screen recorders, PNG/QuickTime Animation) keep their colours (BT.709 conversion and colour tags).
- Test works for older QuickTime files whose audio can't be copied as is.
- Audio with more than 8 channels is mixed down to 7.1 (with a note) instead of failing; multichannel audio gets a bitrate per channel.

#### Fixed — launch, update, security
- The app quits right away when its window is closed (it could stay in the background for up to ~20 s).
- If an update fails to install, the previous version is started again; after updating an "all users" installation the app
  starts as the user, not as administrator.
- A blank window (WebView2 failed, read-only portable folder) falls back to the browser.
- A second Windows user on the same PC can run the app.
- Safer handling of release tags, update installs (no double download), Explorer calls and imported history files
  (wrong field types, network paths are never touched).
- README.txt: how to keep your data when you move to a new portable zip; a note that an update replaces your own FFmpeg.

### Русский

**Первый стабильный выпуск.** Условия 1.0 выполнены (две недели после 0.9.5 без сообщений о критических ошибках, автотесты при
каждой сборке, непроверенные режимы помечены как «экспериментальные», встроенное обновление работает). Перед выпуском всю
программу прошли четыре независимые проверки; всё найденное исправлено (ниже), на каждый случай с данными — новые автотесты.

#### Исправлено — твои файлы
- Существующий файл в папке результата считается прежним результатом, только если и оригинал, и этот файл совпадают с тем,
  что записано после сжатия. Раньше другое видео с тем же именем (например, карта камеры с тем же `GH010001.MP4`) могло
  пропуститься как «уже сжато» или быть перезаписано. Теперь оно получает свободное имя `имя (2).mp4`; готовый результат
  никогда не перезаписывает чужой файл. Результаты старых версий и флешки FAT32 после перехода на летнее время узнаются.
- Восстановление после прерванной замены между двумя дисками проверяет скопированный файл (размер и SHA-256) и удаляет
  сжатый файл только после проверки копии на месте оригинала.
- Замена проверяет настоящую длину результата, даже если у оригинала нет длительности в заголовке и нет звука.
- Идущее сжатие больше не может перезаписать файл, который только что поставила замена.
- Если оригинал меняется во время сжатия, задача завершается ошибкой, а не «готово».
- VMAF «Теста» учитывается только для того же файла, на котором он сделан.
- Результат заметно короче оригинала (повреждённый или недописанный файл) получает пометку.
- История записывается по порядку и сбрасывается на диск — внезапное выключение не теряет последнее изменение.
- Временные файлы прерванной замены больше не предлагаются как исходники; выбранная папка вывода с именем `compressed` не удаляется.

#### Исправлено — сжатие
- Видео без длительности в заголовке (записи из браузера, склеенные TS): длительность измеряется в фоне; прогноз «Теста» и
  прогресс верные, либо прогноз честно помечен как неизвестный.
- RGB-исходники (часть программ записи экрана, PNG/QuickTime Animation) сохраняют цвета (преобразование BT.709 и теги цвета).
- «Тест» работает на старых файлах QuickTime, звук которых нельзя скопировать как есть.
- Звук больше чем на 8 каналов сводится к 7.1 (с пометкой), а не роняет задачу; многоканальному звуку — битрейт по числу каналов.

#### Исправлено — запуск, обновление, безопасность
- Программа сразу завершается при закрытии окна (раньше могла до ~20 с оставаться в фоне).
- Если обновление не установилось, снова запускается прежняя версия; после обновления установки «для всех» программа
  запускается от имени пользователя, а не администратора.
- Пустое окно (сбой WebView2, портабл в папке только для чтения) — откат в браузер.
- Второй пользователь Windows на том же компьютере может запустить программу.
- Надёжнее обработка меток релизов, установки обновления (без двойной загрузки), вызова Проводника и импортированной истории
  (неверные поля, сетевые пути не трогаются).
- README.txt: как сохранить данные при переходе на новый портабл-архив; обновление заменяет своё FFmpeg.

## [0.9.5] — 2026-11-13

### English

#### Changed
- The program's launcher (the PyInstaller bootloader inside `Framewring.exe`) is now compiled from source in our own
  GitHub Actions build, from the PyInstaller 6.22.3 source archive checked by SHA-256, instead of using the ready-made one.
- Updated documentation: how to run the tests, supported versions, versions of bundled components; new screenshots
  of 0.9.4/0.9.5 (experimental marks, **📤 Share result**). The *Feature request* and *Bug report* forms ask for the version.

### Русский

#### Изменено
- Загрузчик программы (загрузчик PyInstaller внутри `Framewring.exe`) теперь собирается из исходников в нашей сборке
  GitHub Actions — из исходного архива PyInstaller 6.22.3 со сверкой SHA-256, а не берётся готовым.
- Обновлена документация: как запускать тесты, поддерживаемые версии, версии встроенных компонентов; новые скриншоты
  (пометка «экспериментальный», **«📤 Поделиться результатом»**). Формы *Feature request* и *Bug report* спрашивают версию.

## [0.9.4] — 2026-11-13

### English

#### Added
- **📤 Share result** button under a Test result. It shows exactly what will be sent, then opens a new ready-filled GitHub form (*Test result*) with the test numbers (clip length and sizes, forecast, VMAF, times), the video's parameters (codec, interlacing, resolution, frame rate, bitrate, duration, size, audio codecs), the mode, quality and speed, Windows, CPU, GPU and driver version, FFmpeg and Framewring versions. No file names, paths or user name; nothing is sent until you press *Submit* on GitHub.

#### Changed
- The **♥ Support the author** window mentions Ko-fi (card, PayPal) next to USDT.
- **Releases are built by GitHub Actions** on a clean Windows machine from the public source code, with a build provenance
  attestation for the installer and the portable zip (`gh attestation verify <file> -R remrem23/framewring`).
  Automated tests (safe replacement of originals, history, real compression on the CPU) run on every build.
- **Experimental modes.** Modes that have not been tested on real hardware yet (*AMD GPU · AV1*, *Intel GPU · H.265*, *Intel GPU · AV1*, *Mac GPU · H.265*) are marked **experimental** in the mode list, with a hint asking to share a Test result. They are no longer marked *recommended* or chosen automatically while a tested mode works: on a PC with only Intel graphics the CPU mode is now the recommended one for new users, while users who already saved a mode keep it. You can still pick an experimental mode yourself. A mode confirmed on real hardware loses the label in a later version.

### Русский

#### Добавлено
- Кнопка **«📤 Поделиться результатом»** под результатом «Теста». Она показывает, что именно отправится, и открывает новую заполненную форму на GitHub (*Test result*): цифры теста (длина и размеры куска, прогноз, VMAF, время), параметры видео (кодек, чересстрочность, разрешение, частота кадров, битрейт, длительность, размер, аудиокодеки), режим, качество и скорость, Windows, процессор, видеокарта и версия драйвера, версии FFmpeg и Framewring. Без имён файлов, путей и имени пользователя; ничего не отправится, пока ты не нажмёшь *Submit* на GitHub.

#### Изменено
- В окне **«♥ Поддержать автора»** упомянут Ko-fi (карта, PayPal) рядом с USDT.
- **Релизы собирает GitHub Actions** на чистой Windows из открытого исходного кода, с подтверждением происхождения
  установщика и портабл-архива (`gh attestation verify <файл> -R remrem23/framewring`). При каждой сборке проходят
  автоматические тесты (безопасная замена оригиналов, история, настоящее сжатие на процессоре).
- **Экспериментальные режимы.** Режимы, ещё не проверенные на реальном железе («Видеокарта AMD · AV1», «Видеокарта Intel · H.265», «Видеокарта Intel · AV1», «Видеокарта Mac · H.265»), помечены в списке режимов как **«экспериментальный»** с подсказкой поделиться результатом «Теста». Пока работает проверенный режим, они больше не получают пометку «рекомендую» и не выбираются автоматически: на компьютере только с графикой Intel новым пользователям теперь рекомендуется режим на процессоре, а у тех, кто уже сохранил режим, он остаётся. Выбрать экспериментальный режим вручную по-прежнему можно. Режим, подтверждённый на реальном железе, теряет пометку в одной из следующих версий.

## [0.9.3] — 2026-11-12

### English

#### Added
- **Replace originals with compressed files — only when you choose to.** A finished file gets a **⇄ Replace original** button: it opens the replace window with that file highlighted and ticks it only if it has no warnings. **⇄ Replace originals…** under the list opens the same window with all compressed videos and nothing ticked. Each row shows the compressed file's path, how much space it frees and warnings (quality not checked with **Test** — a Test counts only if it was made with the same mode and quality as the compression —, low VMAF, editing source such as ProRes, tracks missing from the compressed file, small saving); nothing is replaced without a final confirmation that lists the ticked files and their warnings. Right after compression Framewring computes a **SHA-256 checksum** of the compressed file (phase *Computing the checksum*). For every ticked file it re-checks the checksum (any changed byte stops the replacement), **decodes the whole compressed file** and checks its duration (tolerance: 0.1% of the length, at least 1 s, at most 3 s), audio tracks and audio length against the original, makes sure the original hasn't changed since compression, then puts the compressed file in the original's place (same folder and name, `.mp4`) and sends the **original to the Windows Recycle Bin**, so it can be restored. If anything goes wrong before that step, nothing is changed. Afterwards an empty folder named `compressed` is removed (never a custom output folder).
- The Recycle Bin step is checked beforehand: replacing is blocked on drives without a Recycle Bin (network, removable), when the Recycle Bin is turned off for the drive, for files larger than the free space of the drive's Recycle Bin, and for paths longer than ~250 characters (Windows would delete such a file permanently instead of recycling it — verified). If Windows would still delete permanently, it asks first; afterwards Framewring confirms the original is in the Recycle Bin and warns if not.
- Result of each file: done; **⚠** warning when the original is in the Recycle Bin but something after that needs attention (it was not found in the bin, or the new file kept its temporary name); error when the original was not replaced.
- History entries without a checksum (from older versions) and entries imported from another history file can't be used to replace — compress the file again.
- **“How it works”** hint on first start.
- **History Export… / Import…**

#### Fixed
- False **Kept as is** on videos with a complex beginning and a static rest. Early stop now compares the output size with the bytes of the original that ffmpeg has already read (the same part of the video) instead of the elapsed percentage: it stops when the output is at least 110% of what was read after at least 10% is read, or at least 102% after at least 30%; without read counters (outside Windows) only when the output already reaches 97% of the original. The final check is unchanged: a result that is not at least 3% smaller is deleted.
- A damaged queue or history entry no longer prevents Framewring from starting: it is skipped.
- History writes are serialized, so simultaneous updates (compression and replacement) no longer overwrite each other.
- The single-instance check uses the named mutex before anything else, so a second copy recognises the first one even before its window and server are up, shows it and exits.
- History export uses the real *Documents* folder (including one moved to OneDrive) and a timestamped file name, so an earlier export is never overwritten.

### Русский

#### Добавлено
- **Замена оригиналов сжатыми — только по твоему выбору.** У готового файла появилась кнопка **«⇄ Заменить оригинал»**: она открывает окно замены с подсвеченным файлом и отмечает его, только если у него нет предупреждений. **«⇄ Заменить оригиналы…»** под списком открывает то же окно со всеми сжатыми видео, где ничего не отмечено. В каждой строке виден путь к сжатому файлу, сколько места освободится, и предупреждения (качество не проверено **«Тестом»** — тест учитывается, только если он сделан с теми же режимом и качеством, что и сжатие, — низкий VMAF, монтажный исходник вроде ProRes, в сжатом файле нет части дорожек, маленький выигрыш); ничего не заменяется без отдельного подтверждения со списком отмеченных файлов и их предупреждений. Сразу после сжатия Жмых считает **контрольную сумму SHA-256** сжатого файла (этап «Считаю контрольную сумму»). Для каждого отмеченного файла он сверяет контрольную сумму ещё раз (любой изменённый байт останавливает замену), **декодирует сжатый файл целиком** и сверяет с оригиналом длительность (допуск — 0,1% длины, не меньше 1 с и не больше 3 с), звуковые дорожки и длину звука, убеждается, что оригинал не менялся после сжатия, затем ставит сжатый файл на место оригинала (та же папка и имя, `.mp4`), а **оригинал отправляет в корзину Windows** — его можно восстановить. Если что-то сорвётся до этого шага, ничего не меняется. После замены пустая папка с именем `compressed` убирается (выбранная тобой папка вывода — никогда).
- Шаг с корзиной проверяется заранее: замена заблокирована на дисках без корзины (сетевые, съёмные), если корзина для диска отключена, для файлов больше свободного места в корзине диска и для путей длиннее ~250 символов (такой файл Windows удалила бы насовсем, мимо корзины, — проверено). Если Windows всё же собралась бы удалить насовсем, она сначала спросит; после замены Жмых проверяет, что оригинал в корзине, и предупреждает, если нет.
- Итог по каждому файлу: готово; предупреждение **⚠**, если оригинал в корзине, но что-то после этого требует внимания (его не нашли в корзине или новый файл остался с временным именем); ошибка, если оригинал не заменён.
- Записями истории без контрольной суммы (из старых версий) и записями, импортированными из другого файла истории, заменить нельзя — сожми файл заново.
- Подсказка **«Как это работает»** при первом запуске.
- **Экспорт и импорт истории.**

#### Исправлено
- Ложное **«Оставлен как есть»** у видео со сложным началом и статичным продолжением. Ранняя остановка теперь сравнивает размер результата с объёмом оригинала, который ffmpeg уже прочитал (тот же участок видео), а не с прошедшим процентом: сжатие останавливается, если результат не меньше 110% прочитанного, когда прочитано не меньше 10%, или не меньше 102%, когда прочитано не меньше 30%; без счётчиков чтения (не в Windows) — только когда результат уже достиг 97% оригинала. Итоговая проверка не изменилась: результат, который меньше оригинала не хотя бы на 3%, удаляется.
- Испорченная запись очереди или истории больше не мешает запуску Жмыха: она пропускается.
- Записи истории идут по одной, поэтому одновременные обновления (сжатие и замена) больше не затирают друг друга.
- Проверка единственного экземпляра использует именованный мьютекс раньше всего остального, поэтому вторая копия узнаёт первую, даже пока у той ещё не открылись окно и сервер, показывает её и завершается.
- Экспорт истории сохраняет в настоящую папку «Документы» (в том числе перенесённую в OneDrive) под именем с датой и временем, поэтому прежний экспорт никогда не перезаписывается.

## [0.9.2] — 2026-11-12

### English

#### Changed
- **Thorough** speed for **CPU · AV1** now uses SVT-AV1 preset 4 instead of 5: on a 1080p test the file is ~7% smaller than before (~16% smaller than **Normal**) and encoding takes ~1.7× as long as **Normal** ([#1](https://github.com/remrem23/framewring/issues/1)).

#### Added
- **Backups of your data.** Settings, history and the queue are saved with up to 3 backup copies. If a file is damaged or the data folder is deleted, Framewring restores it from the newest good copy on the next start. The installed version keeps the backups in `%LOCALAPPDATA%\Framewring\backup` — separately from the data folder.

#### Fixed
- An unfinished `.part.mp4` is no longer left behind when you quit in the middle of compression or after a crash: it is removed on exit, or on the next start.

### Русский

#### Изменено
- Скорость **«Тщательно»** для **«Процессор · AV1»** теперь использует пресет 4 у SVT-AV1 вместо 5: на тесте 1080p файл на ~7% меньше прежнего (на ~16% меньше, чем **«Обычно»**), а сжатие идёт примерно в 1,7 раза дольше, чем **«Обычно»** ([#1](https://github.com/remrem23/framewring/issues/1)).

#### Добавлено
- **Резервные копии данных.** Настройки, история и очередь сохраняются с резервными копиями (до 3 штук). Если файл повреждён или папку данных удалили, при следующем запуске Framewring восстановит всё из последней целой копии. Установленная версия хранит копии в `%LOCALAPPDATA%\Framewring\backup` — отдельно от папки данных.

#### Исправлено
- Недоделанный `.part.mp4` больше не остаётся, если выйти посреди сжатия или после сбоя: он удаляется при выходе или при следующем запуске.

## [0.9.1] — 2026-11-11

### English

#### Fixed
- **No more files bigger than the original.** Re-encoding a video that is already efficiently compressed (e.g. HEVC at a modest bitrate) could produce a *larger* file and waste hours. Now Framewring watches the output size while compressing: if it's clear after 10–25% of the file that the result won't be smaller, it stops early. If a finished result is not at least 3% smaller, it is deleted. In both cases the original is untouched and the video is marked **Kept as is**; **↻ Retry** (e.g. with **Compact**) stays available.

### Русский

#### Исправлено
- **Больше никаких файлов крупнее оригинала.** Пережатие уже эффективно сжатого видео (например, HEVC с умеренным битрейтом) могло дать *больший* файл и отнять часы. Теперь Framewring следит за размером во время сжатия: если через 10–25% файла видно, что результат не станет меньше, сжатие останавливается сразу. Если готовый результат меньше оригинала не хотя бы на 3%, он удаляется. В обоих случаях оригинал не тронут, а видео помечается **«Оставлен как есть»**; **«↻ Повторить»** (например, с **«Компактным»**) остаётся доступной.

## [0.9.0] — 2026-11-11

### English

First public release.

#### Added
- **Find heavy videos** on all drives: Everything index (seconds) or a multi-threaded folder walk; estimated savings,
  duplicate detection, editing codecs (ProRes, DNxHD) not ticked automatically. After a long search without Everything —
  an unobtrusive hint to install it (can be hidden).
- Compression on an **Nvidia GPU** (AV1, H.265) and on the **CPU** (x265, SVT-AV1); the GPU is recommended by default when available.
- **AMD and Intel GPUs:** modes *AMD GPU · AV1*, *AMD GPU · H.265* (AMF, 10-bit, constant QP) and *Intel GPU · AV1*,
  *Intel GPU · H.265* (Quick Sync, ICQ). Every mode is test-encoded on startup; a failed GPU mode is greyed out with
  the reason only if that vendor's GPU is in the PC, modes for absent vendors are hidden. Recommended order:
  Nvidia AV1 → Nvidia H.265 → AMD H.265 → Intel H.265 → AMD AV1 → Intel AV1 → CPU (AMD AV1 and Intel AV1 stay below
  H.265 until verified on real hardware). AMD H.265 is verified on Ryzen integrated graphics; AMD AV1 and Intel are not
  yet tested on real hardware.
- **Test** on a piece of the video: forecast of size and time, VMAF.
- The queue and the compression **history** survive restarts; **↻ Retry** for failed files; **📂 Compressed / 📂 Original**.
- "Finishing the file" stage with progress; warnings about a disabled page file and low free space.
- **Interface in 7 languages:** English, Russian, German, French, Spanish, Portuguese and Simplified Chinese; language list in the header (defaults to the Windows language).
  Name **Framewring**; version number in the interface.
- **Own app window** (Edge WebView2) instead of a console and a browser tab; closing during compression asks
  "Stop and quit?". Without WebView2 the app opens in the browser and says so. Starting it again brings up the open window.
- **Drag & drop** files and folders onto the window.
- **App-style layout:** settings stay pinned on the left, the file list, search and history scroll separately on the right; the window title bar matches the dark theme.
- **Windows build:** `Framewring.exe` (PyInstaller, Python 3.12) with an icon and version info; FFmpeg bundled;
  third-party license texts shipped in the `licenses` folder.
- **Installer** (Inno Setup): no admin rights, `%LOCALAPPDATA%\Programs\Framewring`, Start menu and optional desktop shortcut,
  uninstall via *Apps*; settings and history are kept on uninstall. The installer closes a running copy and removes stale files on upgrade.
- **Portable zip** (data in `data\` next to the exe). `SHA256SUMS.txt` for both.
- Data folder depends on how the app runs: from source — next to `app.py`; portable — `data\`; installed — `%APPDATA%\Framewring`.
  The exe writes its log to `framewring.log` there.
- **♥ Support the author** opens a window with a link to the official [support page](DONATE.md) on GitHub —
  there are no wallet addresses in the program, so a modified copy cannot swap them.
- **🐞 Report a bug** in the header: opens the GitHub bug-report form with the program version and install type, Windows
  version, graphics cards, FFmpeg version and mode pre-filled (everything is visible before sending; a free GitHub account
  is needed); **📂 Show the log** opens the folder with `framewring.log`.
- **Update check and one-click update:** once per launch the app asks GitHub for the newest version (setting *Check for
  updates on startup*). If there is one, a bar offers *Update* / *What's new* / *Later*. The installed version downloads
  the new setup.exe, verifies its SHA-256 against `SHA256SUMS.txt` of the release, installs silently and restarts, keeping
  settings, queue and history; portable and source versions get *Download* (the release page).
- License: GNU GPL v3.

#### Changed
- **Stop** asks for confirmation.
- The file dialog opens inside the program (no separate Python process).
- Layout fixes for small windows.
- The page-file warning can be hidden with **✕** (remembered).

#### Fixed
- **Never overwrite originals or unrelated files:** a result in the source folder gets a `_compressed` suffix; same-folder detection
  works through junctions and different path spellings; which outputs belong to Framewring is remembered across sessions
  via the history; name collisions are detected case-insensitively.
- **Variable-frame-rate** MKV no longer drops frames (`-fps_mode passthrough`); test VMAF on VFR video fixed.
- VMAF was underestimated (~75 instead of ~96) because frames were matched by time.
- **Security:** the interface token can no longer be read by other local processes (the UI is served at a tokenized URL,
  status requires the token); anti-framing headers. `/api/ping` and `/api/show` refuse requests made from web pages.
- Layout at the minimum window size: the search results list and the history now fit and scroll correctly.
- Links in the interface are easier to read.
- SVT-AV1 crash on low memory; one-off memory errors are retried.
- FFmpeg kept running after the window was closed; two instances shared one port.
- Losing a finished file if an antivirus or a player held it; result name collisions.
- Interlaced video, MKV subtitles, odd resolutions, cover art picked instead of video, file date.

### Русский

Первый публичный выпуск.

#### Добавлено
- **Поиск тяжёлых видео** на дисках: индекс Everything (секунды) или многопоточный обход; оценка экономии, дубликаты,
  монтажные кодеки (ProRes, DNxHD) не отмечаются автоматически. После долгого поиска без Everything — ненавязчивая подсказка
  установить его (можно скрыть).
- Сжатие на **видеокарте Nvidia** (AV1, H.265) и **процессоре** (x265, SVT-AV1); видеокарта рекомендуется по умолчанию, если есть.
- **Видеокарты AMD и Intel:** режимы «Видеокарта AMD · AV1», «Видеокарта AMD · H.265» (AMF, 10 бит, постоянный QP)
  и «Видеокарта Intel · AV1», «Видеокарта Intel · H.265» (Quick Sync, ICQ). При запуске каждый режим проверяется пробным
  кодированием; режим видеокарты, не прошедший проверку, показывается серым с причиной, только если видеокарта этого
  производителя в компьютере есть, режимы отсутствующих производителей скрыты. Порядок рекомендации:
  Nvidia AV1 → Nvidia H.265 → AMD H.265 → Intel H.265 → AMD AV1 → Intel AV1 → процессор (AMD AV1 и Intel AV1 стоят ниже
  H.265, пока не проверены на реальном железе). AMD H.265 проверен на встроенной графике Ryzen; AMD AV1 и Intel на реальном
  железе ещё не проверялись.
- **Тест** на куске видео: прогноз размера и времени, VMAF.
- Очередь и **история** сжатия сохраняются между запусками; «↻ Повторить» для неудачных файлов; «📂 Сжатый / 📂 Оригинал».
- Этап «Дописываю файл» с прогрессом; предупреждения о выключенном файле подкачки и свободном месте.
- **Интерфейс на 7 языках:** русский, английский, немецкий, французский, испанский, португальский и китайский (упрощённый); выбор в шапке (по умолчанию — язык Windows).
  Названия: **Framewring** (англ.), **Framewring Жмых** (рус.); номер версии в интерфейсе.
- **Своё окно программы** (Edge WebView2) вместо консоли и вкладки браузера; при закрытии во время сжатия — вопрос
  «Остановить и выйти?». Без WebView2 программа открывается в браузере и сообщает об этом. Повторный запуск поднимает открытое окно.
- **Перетаскивание** файлов и папок в окно.
- **Раскладка как у приложения:** настройки всегда видны слева, список файлов, поиск и история листаются отдельно справа; полоса заголовка окна — в цвет тёмной темы.
- **Сборка для Windows:** `Framewring.exe` (PyInstaller, Python 3.12) со значком и сведениями о версии; FFmpeg в комплекте;
  тексты лицензий сторонних компонентов — в папке `licenses`.
- **Установщик** (Inno Setup): без прав администратора, `%LOCALAPPDATA%\Programs\Framewring`, ярлык в «Пуске» и по желанию
  на рабочем столе, удаление через «Приложения»; настройки и история при удалении сохраняются. При обновлении установщик
  закрывает запущенную программу и удаляет устаревшие файлы.
- **Портабл-архив** (данные в `data\` рядом с exe). `SHA256SUMS.txt` для обоих.
- Папка данных зависит от способа запуска: из исходников — рядом с `app.py`; портабл — `data\`; установленная — `%APPDATA%\Framewring`.
  Журнал exe-версии — там же, `framewring.log`.
- **«♥ Поддержать автора»** открывает окно со ссылкой на официальную [страницу поддержки](DONATE.md#русский) на GitHub —
  адресов кошельков в программе нет, подменить их в копии нельзя.
- **«🐞 Сообщить об ошибке»** в шапке: открывает форму на GitHub, где уже заполнены версия программы и тип установки,
  версия Windows, видеокарты, версия FFmpeg и режим (всё видно до отправки; нужен бесплатный аккаунт GitHub);
  **«📂 Показать журнал»** открывает папку с `framewring.log`.
- **Проверка обновлений и обновление в один клик:** один раз при запуске программа спрашивает у GitHub номер новейшей
  версии (настройка «Проверять обновления при запуске»). Если она есть, появляется полоса «Обновить» / «Что нового» / «Позже».
  Установленная версия скачивает новый setup.exe, сверяет его SHA-256 с `SHA256SUMS.txt` релиза, тихо устанавливает и
  перезапускается, сохраняя настройки, очередь и историю; портабл-версия и запуск из исходников получают «Скачать» (страница релиза).
- Лицензия: GNU GPL v3.

#### Изменено
- **«Стоп»** спрашивает подтверждение.
- Окно выбора файлов открывается внутри программы (без отдельного процесса Python).
- Вёрстка исправлена для маленьких окон.
- Предупреждение о файле подкачки можно скрыть крестиком **✕** (запоминается).

#### Исправлено
- **Оригиналы и чужие файлы никогда не перезаписываются:** результат в папке оригинала получает суффикс `_compressed`;
  совпадение папок определяется и через junction-ссылки и разное написание пути; какие файлы созданы Framewring,
  запоминается между сеансами по истории; совпадение имён проверяется без учёта регистра.
- Видео с **переменной частотой кадров** (MKV) больше не теряет кадры (`-fps_mode passthrough`); исправлен VMAF теста для такого видео.
- VMAF занижался (~75 вместо ~96) из-за сопоставления кадров по времени.
- **Безопасность:** токен интерфейса больше не может прочитать другой локальный процесс (интерфейс открывается по адресу с токеном,
  статус требует токен); заголовки против встраивания в чужие страницы. `/api/ping` и `/api/show` отклоняют запросы с веб-страниц.
- Вёрстка при минимальном размере окна: список результатов поиска и история теперь помещаются и листаются правильно.
- Ссылки в интерфейсе стало легче читать.
- Падение SVT-AV1 при нехватке памяти; разовые сбои памяти повторяются.
- ffmpeg оставался работать после закрытия окна; два экземпляра делили один порт.
- Потеря готового файла, если его держал антивирус или плеер; коллизии имён результатов.
- Черезстрочное видео, субтитры MKV, нечётное разрешение, обложка вместо видео, дата файла.

[0.9.3]: https://github.com/remrem23/framewring/releases/tag/v0.9.3
[0.9.2]: https://github.com/remrem23/framewring/releases/tag/v0.9.2
[0.9.1]: https://github.com/remrem23/framewring/releases/tag/v0.9.1
[0.9.0]: https://github.com/remrem23/framewring/releases/tag/v0.9.0

---

<a id="русский"></a>
## Русский

Журнал изменений ведётся по формату [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/), версии — по [SemVer](https://semver.org/lang/ru/).
Каждая версия описана сначала на английском, затем на русском — см. подраздел **«Русский»** внутри каждой версии выше.
Подробная история разработки — в [DEVLOG.md](DEVLOG.md#русский).
