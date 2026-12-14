# Mirror Match

Mirror Match — игра для двух человек перед одной веб-камерой. Игроки стоят в
левой и правой половинах кадра и повторяют позу, показанную в центре экрана.
Модель YOLO определяет положения частей тела, а игра сравнивает их с целевой
позой. За более точное повторение начисляется очко; при равенстве очко получают
оба игрока.

## Что нужно для игры

- Компьютер с Linux, Windows или macOS, веб-камерой, экраном и звуком.
- Два игрока, каждый в своей половине кадра.
- Хорошее освещение и свободное место перед камерой для распознавания поз.

Игра использует OpenCV для камеры и окна, Ultralytics YOLO для определения
поз, NumPy для сравнения и Pygame для музыки. Модель `yolo26s-pose.pt` и
фоновые записи находятся в проекте.

## Установка и запуск из исходников

Проект проверен на Python 3.12. На Linux в каталоге проекта выполните:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python release.py
```

На Windows в PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe release.py
```

На macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python release.py
```

`release.py` откроет новое окно терминала, спросит номер камеры (обычно `0`),
закроет это окно и откроет игру отдельно.
Для прямого запуска можно использовать `python main.py`;
в этом случае номер камеры берётся из `current_camera.py` (`CURRENT_CAMERA = 0`
по умолчанию). Если нужная камера не открывается, измените это число или
попробуйте другой номер при запуске через `release.py`.

### GPU при прямом запуске

`main.py` по умолчанию использует CPU. Для NVIDIA GPU установите версию
PyTorch с CUDA по [официальной инструкции](https://docs.pytorch.org/get-started/)
и проверьте, что `python -c "import torch; print(torch.cuda.is_available())"`
выводит `True`. Затем запустите:

```bash
python main.py --camera 0 --device cuda:0
```

Вариант `--device auto` использует CUDA, если она доступна, и CPU в остальных
случаях. Если CUDA недоступна, принудительный `cuda:0` выдаст понятную ошибку.
Готовый CPU-бинарник из `dist/` работает только на CPU; переключатель относится
к запуску из исходников.

## Как играть

1. Запустите игру и укажите номер камеры.
2. Встаньте перед камерой: по одному человеку с каждой стороны экрана.
3. Нажмите мышью на стартовом экране.
4. Повторяйте позу в центре. Вверху показаны точность (`Match`) и счёт (`Score`)
   каждого игрока.
5. Когда поза меняется, игрок с большей точностью получает очко. При равной
   точности очко получают оба. Счёт начисляется только пока распознаны оба
   игрока.
6. После 60 смен поз появляется итоговый экран. Нажмите мышью, `Esc` или `Q`,
   чтобы закрыть игру. Во время игры `Esc` или `Q` переводят к итогам.

Пример: если при смене позы слева `Match: 82%`, а справа `Match: 74%`, очко
получит игрок слева. Следующая поза выбирается случайно.

## Готовый исполняемый файл

Для сборки на Linux используйте отдельное окружение с CPU-версией PyTorch:

```bash
python3 -m venv .build-venv
.build-venv/bin/python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
.build-venv/bin/python -m pip install -r requirements.txt pyinstaller
.build-venv/bin/python build_release.py
```

На Windows в PowerShell:

```powershell
py -m venv .build-venv
.\.build-venv\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
.\.build-venv\Scripts\python.exe -m pip install -r requirements.txt pyinstaller
.\.build-venv\Scripts\python.exe build_release.py
```

На macOS:

```bash
python3 -m venv .build-venv
.build-venv/bin/python -m pip install -r requirements.txt pyinstaller
.build-venv/bin/python build_release.py
```

Скрипт сборки требует PyTorch без CUDA. PyInstaller создаёт исполняемый файл
для той ОС, на которой запущен, поэтому команды нужно выполнить на каждой
нужной системе.

Файлы появятся в `dist/`:

| Система | Файл для двойного клика | Исполняемый файл |
| --- | --- | --- |
| Linux | `MirrorMatch.desktop` или `MirrorMatch` | `MirrorMatch` |
| Windows | `MirrorMatch.exe` | `MirrorMatch.exe` |
| macOS | `MirrorMatch.app` | `MirrorMatch` |

Прямой запуск бинарника открывает **новое** окно терминала для ввода номера
камеры. После ввода терминал закрывается, а игра запускается отдельным
процессом. На macOS для двойного клика рекомендуется `MirrorMatch.app`:
при первом запуске система может запросить разрешение управлять Terminal.
Модель, музыка, Python и необходимые библиотеки упакованы в исполняемый файл:
отдельная установка Python для игры не нужна.
На Linux рабочий стол может попросить разрешить запуск `.desktop`-файла.
Этот файл содержит абсолютный путь к бинарнику, поэтому после переноса `dist/`
его нужно пересоздать сборкой.

## Размер релиза

Linux-бинарник с CPU-версией PyTorch занимает около 438 МБ. Он содержит
Python, OpenCV, Ultralytics, PyTorch, модель и музыку. Прежняя сборка из
окружения с CUDA занимала около 3 ГБ: вместе с ней упаковывались библиотеки
NVIDIA и Triton. Во время запуска PyInstaller временно распаковывает один
файл в системный каталог временных файлов, поэтому там тоже требуется
свободное место. Игра выполняет распознавание поз на CPU.

Если игра закрывается с ошибкой после ввода камеры, подробности сохраняются в
кеше: `~/.cache/mirror-match/error.log` на Linux,
`~/Library/Caches/MirrorMatch/error.log` на macOS или
`%LOCALAPPDATA%\MirrorMatch\Cache\error.log` на Windows. Лог создаётся только
при ошибке и удаляется при следующем запуске игры. Чтобы отдельно проверить
встроенную модель, музыку и игровую сцену на двух тестовых кадрах, запустите
`./dist/MirrorMatch --check-game` на Linux или соответствующий исполняемый
файл с тем же аргументом на другой ОС.

## Статус и ограничения

Linux-релиз для CPU собран; проверены открытие отдельного терминала, ввод номера
камеры, запуск игры, загрузка ресурсов и обработка двух тестовых кадров.
Полный игровой сеанс пока не проверен. Сборки Windows и macOS нужно запускать
на соответствующих системах; здесь они не проверялись.
Для игры нужны работающие камера, звук и графический рабочий стол.
Игра рассчитана на двух человек и проверяет
позы только при обнаружении обоих игроков.
