---
title: "Гид по Windows (WSL2)"
description: "Запуск Hermes Agent в Windows через WSL2 — установка, обмен файлами между Windows и Linux, сеть и типичные подводные камни"
sidebar_label: "Windows (WSL2)"
sidebar_position: 2
---

# Гид по Windows (WSL2)

Hermes Agent теперь поддерживает **и** нативный Windows, **и** WSL2. Эта страница посвящена пути через WSL2; для нативной установки через PowerShell см. отдельный **[гид по Windows (Native)](./windows-native)**.

**Когда лучше выбрать WSL2 вместо нативного Windows:**
- Вам нужен встроенный терминал дашборда (`/chat`-вкладка) — этой панели требуется POSIX PTY, и она доступна только в WSL2.
- Вы много работаете в POSIX-ориентированной среде и хотите, чтобы сеансы Hermes использовали те же файловую систему и пути, что и ваши dev-инструменты.
- У вас уже есть готовая среда WSL2, и вы не хотите поддерживать отдельную нативную установку.

**Когда нативный Windows вполне подходит или даже лучше:**
- Интерактивный чат, gateway (Telegram/Discord и т. д.), cron scheduler, browser tool, MCP servers и большинство возможностей Hermes нормально работают в Windows напрямую.
- Вам не хочется каждый раз думать о границе WSL ↔ Windows, когда вы открываете файл или URL.

В WSL2 по сути есть два компьютера: ваш Windows-хост и Linux-VM, которой управляет WSL. Большая часть путаницы возникает из-за того, что непонятно, в каком из них вы находитесь в конкретный момент.

Этот гид разбирает те части этой развилки, которые особенно важны для Hermes: установка WSL2, перенос файлов между Windows и Linux, сетевое взаимодействие в обе стороны и типичные проблемы, с которыми люди действительно сталкиваются.

:::info 简体中文
Краткая инструкция по минимальному пути установки на китайском языке ведётся на этой же странице — переключитесь через меню **language** в правом верхнем углу и выберите **简体中文**.
:::

## Зачем WSL2 вместо нативного Windows

Нативная установка Windows работает прямо в Windows: ваш терминал Windows (PowerShell, Windows Terminal и т. п.), пути файловой системы Windows (`C:\Users\…`) и процессы Windows. Hermes использует Git Bash для запуска shell-команд, как сегодня делают Claude Code и другие агенты в Windows, — это позволяет обойти разрыв между POSIX и Windows без полной переписи.

WSL2 запускает настоящий Linux-ядро в лёгкой виртуальной машине, поэтому Hermes внутри него почти ничем не отличается от запуска на Ubuntu. Это особенно ценно, когда вам нужна настоящая POSIX-среда: `fork`, `/tmp`, UNIX-сокеты, семантика сигналов, терминалы на базе PTY, оболочки вроде `bash`/`zsh` и инструменты вроде `rg`, `git`, `ffmpeg`, которые ведут себя так же, как на Linux.

Практические следствия WSL2:

- CLI Hermes, gateway, сеансы, память, навыки и runtime инструментов живут внутри Linux-VM.
- Программы Windows (браузеры, нативные приложения, Chrome с вашим авторизованным профилем) находятся снаружи.
- Каждый раз, когда вам нужно заставить их взаимодействовать — обменяться файлами, открыть URL, управлять Chrome, обратиться к локальному model server или показать Hermes gateway на телефоне, — вы пересекаете границу. Именно об этих границах и рассказывает этот гид.

## Установка WSL2

Из **PowerShell с правами администратора** или из Windows Terminal:

```powershell
wsl --install
```

На свежей Windows 10 22H2+ или Windows 11 эта команда установит ядро WSL2, компонент Virtual Machine Platform и дистрибутив Ubuntu по умолчанию. После запроса перезагрузите компьютер. Затем откроется Ubuntu и попросит указать имя пользователя и пароль Linux — это **новый Linux-пользователь**, не связанный с вашей учётной записью Windows.

Проверьте, что у вас действительно WSL2, а не устаревший WSL1:

```powershell
wsl --list --verbose
```

В выводе должна быть `VERSION  2`. Если у какого-то дистрибутива указана `VERSION  1`, переведите его:

```powershell
wsl --set-version Ubuntu 2
wsl --set-default-version 2
```

Hermes ненадёжно работает в WSL1 — этот режим транслирует Linux syscalls на лету, и некоторые поведенческие детали (procfs, сигналы, сеть) отличаются от настоящего Linux.

### Выбор дистрибутива

Мы тестируемся на Ubuntu (LTS). Debian тоже работает. Arch и NixOS подойдут тем, кому они нужны, но установщик в одну строку ожидает Debian-подобную систему с `apt` — для этого пути см. [гид по настройке Nix](/docs/getting-started/nix-setup).

### Включение systemd (рекомендуется)

Управлять Hermes gateway (и любыми другими долгоживущими процессами) проще через systemd. В современном WSL его нужно включить один раз внутри дистрибутива:

```bash
sudo tee /etc/wsl.conf >/dev/null <<'EOF'
[boot]
systemd=true

[interop]
enabled=true
appendWindowsPath=true

[automount]
options = "metadata,umask=22,fmask=11"
EOF
```

Затем из PowerShell:

```powershell
wsl --shutdown
```

Снова откройте терминал WSL. Команда `ps -p 1 -o comm=` должна вывести `systemd`.

Опция монтирования `metadata` здесь важна: без неё файлы на `/mnt/c/...` не смогут хранить настоящие Linux-биты прав доступа, и это ломает такие вещи, как `chmod +x` для скриптов в путях Windows.

### Установка Hermes внутри WSL

Когда у вас уже открыт shell WSL2:

```bash
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash
source ~/.bashrc
hermes
```

Установщик воспринимает WSL2 как обычный Linux — ничего специфичного для WSL делать не нужно. Полную схему смотрите в разделе [Установка](/docs/getting-started/installation).

## Файловая система: пересечение границы Windows ↔ WSL2

Именно здесь чаще всего и возникают ошибки. Есть **две файловые системы**, и то, куда вы кладёте файлы, важно для производительности, корректности и того, какие инструменты их вообще увидят.

### Два направления

| Direction | Path inside | Path you use |
|---|---|---|
| Windows disk, seen from WSL | `C:\Users\you\Documents` | `/mnt/c/Users/you/Documents` |
| WSL disk, seen from Windows | `/home/you/code` | `\\wsl$\Ubuntu\home\you\code` (or `\\wsl.localhost\Ubuntu\...` on newer builds) |

Обе стороны настоящие, обе работают, но это **не одна и та же файловая система** — под капотом их связывает сетевой протокол 9P. Это имеет вполне ощутимые последствия для скорости и семантики.

### Где хранить Hermes и ваши проекты

**Правило простое: всё, что похоже на Linux-работу, держите внутри Linux-файловой системы.**

- Your Hermes install (`~/.hermes/`) — Linux side. The installer already does this.
- Your git repos that you work on from WSL — Linux side (`~/code/...`, `~/projects/...`).
- Your models, datasets, venvs — Linux side.

Что даёт следование этому правилу:

- **Быстрый I/O.** Операции на `/mnt/c/...` идут через 9P и обычно в 10–100 раз медленнее, чем на нативном ext4. `git status` в репозитории на 10k файлов, который почти мгновенно работает в `~/code`, на `/mnt/c` легко превращается в 15+ секунд.
- **Корректные права.** Биты Linux-прав на `/mnt/c` эмулируются по возможности. Отказы `ssh` из-за "bad permissions" или тихо неработающий `chmod +x` там встречаются регулярно.
- **Надёжные file watchers.** inotify через 9P работает нестабильно — dev servers и test runners на `/mnt/c` нередко пропускают изменения.
- **Без сюрпризов с регистром.** Пути Windows по умолчанию нечувствительны к регистру, Linux — чувствителен. Проекты, где одновременно есть `Readme.md` и `README.md`, ведут себя по-разному в зависимости от стороны.

Класть файлы на `/mnt/c` стоит только тогда, когда вам **нужно**, чтобы они жили на стороне Windows, например чтобы открыть их из GUI-приложения Windows или чтобы Windows Chrome DevTools MCP требовал текущую директорию, доступную из Windows.

### Как переносить файлы туда и обратно

**Из Windows → в WSL:** проще всего открыть Explorer и ввести `\\wsl.localhost\Ubuntu` в адресной строке. После этого можно перетаскивать файлы в `\home\<you>\...`. Либо из PowerShell:

```powershell
wsl cp /mnt/c/Users/you/Downloads/file.pdf ~/incoming/
```

**Из WSL → в Windows:** скопируйте файл в `/mnt/c/Users/<you>/...`, и он сразу появится в Windows Explorer:

```bash
cp ~/reports/output.pdf /mnt/c/Users/you/Desktop/
```

**Открыть файл из WSL в Windows-приложении** (GUI-редактор, браузер и т. п.) можно через `explorer.exe` или `wslview`:

```bash
sudo apt install wslu     # once — gives you wslview, wslpath, wslopen, etc.
wslview ~/reports/output.pdf    # opens with the Windows default handler
explorer.exe .                  # opens the current WSL dir in Windows Explorer
```

**Преобразование путей между двумя мирами:**

```bash
wslpath -w ~/code/project        # → \\wsl.localhost\Ubuntu\home\you\code\project
wslpath -u 'C:\Users\you'        # → /mnt/c/Users/you
```

### Переводы строк, BOM и git

Если вы редактируете файлы на стороне Windows в Windows-редакторе, они могут получить окончания строк `CRLF`. Когда `bash` или Python на Linux-стороне читает их, shell-скрипты ломаются с `bad interpreter: /bin/bash^M`, а Python может споткнуться о BOM в `.env` файлах.

Решение — адекватная настройка git внутри WSL, а не на Windows:

```bash
git config --global core.autocrlf input
git config --global core.eol lf
```

Для файлов, где `CRLF` уже успел появиться:

```bash
sudo apt install dos2unix
dos2unix path/to/script.sh
```

### «Клонировать внутри WSL или на `/mnt/c`?»

Клонируйте внутри WSL. Всегда, если только у вас нет очень конкретной причины сделать иначе. Типичный рабочий процесс Hermes (`hermes chat`, вызовы инструментов, которые сканируют репозиторий через `rg`/`ripgrep`, file watchers, фоновый gateway) будет заметно быстрее и надёжнее в `~/code/myrepo`, чем в `/mnt/c/Users/you/myrepo`.

Один исключительный случай: **MCP-мосты, которые запускают Windows-бинарники.** Если вы используете `chrome-devtools-mcp` через `cmd.exe` (см. [гид по MCP: WSL → Windows Chrome](/docs/guides/use-mcp-with-hermes#wsl2-bridge-hermes-in-wsl-to-windows-chrome)), Windows может ругаться предупреждением `UNC`, если текущая рабочая директория Hermes — `~`. В таком случае запускайте Hermes из каталога под `/mnt/c/`, чтобы Windows-процесс получил cwd с буквой диска.

## Сеть: WSL ↔ Windows

WSL2 работает в лёгкой виртуальной машине со своим сетевым стеком. Это значит, что `localhost` внутри WSL **не равен** `localhost` в Windows — с точки зрения сети это два разных хоста. Для каждого сервиса нужно решить, в какую сторону идёт трафик, и выбрать правильный мост.

Чаще всего встречаются два сценария.

### Сценарий 1 — Hermes в WSL обращается к сервису в Windows

Самый частый случай: вы запускаете **Ollama, LM Studio или llama-server в Windows**, а Hermes (внутри WSL) должен обратиться к этому сервису.

Каноническая инструкция по этому сценарию живёт в гиде по провайдерам: **[WSL2 Networking for Local Models →](/docs/integrations/providers#wsl2-networking-windows-users)**

Коротко:

- **Windows 11 22H2+:** включите mirrored networking mode (`networkingMode=mirrored` в `%USERPROFILE%\.wslconfig`, затем `wsl --shutdown`). После этого `localhost` работает в обе стороны.
- **Windows 10 или старые сборки Windows 11:** используйте IP Windows-хоста (default gateway виртуальной сети WSL) и убедитесь, что сервер в Windows слушает `0.0.0.0`, а не только `127.0.0.1`. Обычно для порта ещё нужна запись в Windows Firewall.

За полной таблицей (адреса привязки Ollama / LM Studio / vLLM / SGLang, однострочники для firewall rule, helpers для динамического IP, workaround для Hyper-V firewall) переходите по ссылке выше — дублировать её здесь не нужно.

### Сценарий 2 — что-то в Windows (или в вашей LAN) обращается к Hermes в WSL

Это обратное направление и оно хуже описано в других местах, но именно оно нужно для:

- использования **веб-дашборда Hermes** из браузера Windows;
- использования **OpenAI-compatible API server** (который открывает `hermes gateway` при `API_SERVER_ENABLED=true`) из инструмента на стороне Windows. См. [страницу возможности API Server](/docs/user-guide/features/api-server);
- проверки **messaging gateway** (Telegram, Discord и т. п.), когда платформа пингует локальный webhook URL — обычно для этого лучше использовать `cloudflared`/`ngrok`, а не прямой проброс портов.

#### Подсценарий 2a: с самого Windows-хоста

На **Windows 11 22H2+ с включённым mirrored mode** ничего делать не нужно. Процесс в WSL, который слушает `0.0.0.0:8080` (или даже `127.0.0.1:8080`), доступен из браузера Windows по адресу `http://localhost:8080`. WSL автоматически публикует такой bind обратно на хост.

В **NAT mode** (Windows 10 / более старые Windows 11) стандартный `localhost forwarding` в WSL2 обычно пробрасывает Linux-bind на `127.0.0.1` в Windows `localhost`, так что сервис Hermes, запущенный с `--host 127.0.0.1`, обычно доступен из Windows как `http://localhost:PORT`. Если это не так:

- явно привяжитесь к `0.0.0.0` внутри WSL;
- найдите IP WSL-VM командой `ip -4 addr show eth0 | grep inet` и обращайтесь к нему из Windows.

#### Подсценарий 2b: с другого устройства в вашей LAN (телефон, планшет, другой ПК)

Вот здесь и начинается настоящая боль. Трафик идёт по цепочке **LAN-устройство → Windows-хост → WSL-VM**, и настроить нужно оба перехода:

1. **Привяжите сервис ко всем интерфейсам внутри WSL.** Процесс, слушающий `127.0.0.1`, никогда не будет доступен извне VM. Используйте `0.0.0.0`.

2. **Сделайте port-forward из Windows в WSL-VM.** В mirrored mode это происходит автоматически. В NAT mode это нужно делать вручную для каждого порта из PowerShell с правами администратора:

   ```powershell
   # Возьмите текущий IP WSL-VM (в NAT mode он меняется при каждом перезапуске WSL)
   $wslIp = (wsl hostname -I).Trim().Split(' ')[0]

   # Проброс Windows-порта 8080 → WSL:8080
   netsh interface portproxy add v4tov4 `
     listenaddress=0.0.0.0 listenport=8080 `
     connectaddress=$wslIp connectport=8080

   # Разрешите порт в Windows Firewall
   New-NetFirewallRule -DisplayName "Hermes WSL 8080" `
     -Direction Inbound -Protocol TCP -LocalPort 8080 -Action Allow
   ```

   Удалить правило позже можно командой `netsh interface portproxy delete v4tov4 listenaddress=0.0.0.0 listenport=8080`.

3. **Укажите LAN-устройству `http://<windows-lan-ip>:8080`.**

Поскольку IP WSL-VM в NAT mode меняется после каждого перезапуска, одноразовое правило доживёт только до следующего `wsl --shutdown`. Для постоянной схемы либо используйте mirrored mode, либо вынесите шаг с port-proxy в скрипт, который запускается при входе в Windows.

Для webhooks от облачных messaging providers (Telegram `setWebhook`, события Slack и т. п.) не мучайтесь с port-forwarding — используйте туннели `cloudflared`. См. [гид по webhooks](/docs/user-guide/messaging/webhooks).

## Долгоживущие сервисы Hermes в Windows

Hermes [Tool Gateway](/docs/user-guide/features/tool-gateway) и API server — это долгоживущие процессы. В WSL2 есть несколько способов держать их постоянно запущенными.

### Внутри WSL через systemd (рекомендуется)

Если вы включили systemd по инструкции выше, `hermes gateway` и API server работают так же, как на любом Linux-машине. Используйте мастер настройки gateway:

```bash
hermes gateway setup
```

Он предложит установить user-unit systemd, чтобы gateway поднимался автоматически при запуске WSL.

### Автозапуск самого WSL при входе в Windows

WSL-VM остаётся живой только пока кто-то ею пользуется. Чтобы gateway был доступен без открытого окна терминала, поднимайте WSL-процесс при входе в Windows через Task Scheduler:

- **Trigger:** At log on (your user).
- **Action:** Start a program
  - Program: `C:\Windows\System32\wsl.exe`
  - Arguments: `-d Ubuntu --exec /bin/sh -c "sleep infinity"`

Это удерживает VM в живом состоянии, а значит, systemd-managed gateway продолжает работать. На Windows 11 также годятся новые сценарии `wsl --install --no-launch` + auto-start; трюк с `sleep infinity` — более переносимый вариант.

## Передача GPU (локальные модели)

WSL2 нативно поддерживает **NVIDIA** GPU начиная с WSL kernel 5.10.43+ — установите обычный драйвер NVIDIA в Windows (не ставьте Linux-драйвер NVIDIA внутри WSL), и `nvidia-smi` внутри WSL увидит GPU. После этого CUDA toolkits, `torch`, `vllm`, `sglang` и `llama-server` будут собираться и работать с реальным GPU как обычно.

Поддержка AMD ROCm и Intel Arc в WSL2 всё ещё развивается и находится за пределами тестового матрица Hermes — с текущими драйверами это может работать, но готового рецепта у нас нет.

Если вы запускаете **нативный Windows** local-model server (Ollama for Windows, LM Studio), который уже использует GPU через Windows-драйверы, передача GPU в WSL вам вообще не нужна — просто следуйте сценарию 1 выше и обращайтесь к серверу по сети из WSL.

## Типичные проблемы

**`Connection refused` при обращении к Ollama / LM Studio в Windows.**
См. [WSL2 Networking](/docs/integrations/providers#wsl2-networking-windows-users). В девяти случаях из десяти сервер привязан к `127.0.0.1`, а ему нужен `0.0.0.0` (для Ollama: `OLLAMA_HOST=0.0.0.0`), либо не хватает правила в firewall.

**Сильная медлительность `git status` / `hermes chat` в репозитории.**
Скорее всего, вы работаете из `/mnt/c/...`. Перенесите репозиторий в `~/code/...` (Linux-сторона). Скорость станет на порядок выше.

**`bad interpreter: /bin/bash^M` в скриптах.**
Это `CRLF`-окончания строк после Windows-редактора. Запустите `dos2unix script.sh` и задайте `core.autocrlf input` в git-конфиге WSL.

**Предупреждение `UNC paths are not supported` от Windows-бинарников, запущенных через MCP.**
Текущая директория Hermes находится внутри Linux-файловой системы, а Windows `cmd.exe` не понимает такой путь. Запускайте Hermes из `/mnt/c/...` для этой сессии либо используйте обёртку, которая делает `cd` в путь, доступный Windows, перед запуском Windows-исполняемого файла.

**Уход часов после сна или гибернации.**
Часы WSL2 могут отставать на минуты после выхода хоста из сна, а это ломает всё, что завязано на сертификаты (OAuth, HTTPS API). Исправить можно так:

```bash
sudo hwclock -s
```

Или установите `ntpdate` и запускайте его при входе.

**DNS перестаёт работать после включения mirrored mode или при подключённом VPN.**
Mirrored mode проксирует сетевые настройки хоста в WSL — если DNS в Windows ведёт себя странно (split-tunnel VPN, корпоративный resolver), WSL унаследует ту же проблему. Обходной путь: переопределите `resolv.conf` вручную (установите `generateResolvConf=false` в `/etc/wsl.conf`, затем запишите свой `/etc/resolv.conf` с `1.1.1.1` или DNS вашего VPN).

**`hermes` не найден после установки.**
Установщик добавляет `~/.local/bin` в PATH вашей оболочки через `~/.bashrc`. Нужно сделать `source ~/.bashrc` (или открыть новый терминал), чтобы это подхватилось в текущем сеансе.

**Windows Defender медленно работает с WSL-файлами.**
Defender сканирует файлы через мост 9P при обращении из Windows, и это усиливает медлительность кросс-граничного доступа в стиле `/mnt/c`. Если вы работаете с WSL-файлами только изнутри WSL, это неважно. Если же вы часто используете Windows-инструменты против `\\wsl$\...`, имеет смысл исключить путь дистрибутива WSL из real-time scanning.

**Заканчивается место на диске.**
WSL2 хранит диск VM как sparse VHDX в `%LOCALAPPDATA%\Packages\...`. Он растёт, но не ужимается автоматически после удаления файлов. Чтобы вернуть место: выполните `wsl --shutdown`, затем из PowerShell с правами администратора запустите `Optimize-VHD -Path <path-to-ext4.vhdx> -Mode Full` (нужны Hyper-V tools) — либо воспользуйтесь более простым путём через `diskpart`, описанным в документации WSL.

## Что читать дальше

- **[Установка](/docs/getting-started/installation)** — реальные шаги установки (Linux/WSL2/Termux используют один и тот же установщик).
- **[Интеграции → Провайдеры → WSL2 Networking](/docs/integrations/providers#wsl2-networking-windows-users)** — канонический глубокий разбор сетевого взаимодействия для local model servers.
- **[Гид по MCP → WSL → Windows Chrome](/docs/guides/use-mcp-with-hermes#wsl2-bridge-hermes-in-wsl-to-windows-chrome)** — как управлять вашим авторизованным Windows Chrome из Hermes внутри WSL.
- **[Tool Gateway](/docs/user-guide/features/tool-gateway)** и **[Web Dashboard](/docs/user-guide/features/web-dashboard)** — долгоживущие сервисы, которые чаще всего хочется показать из WSL остальной сети.
