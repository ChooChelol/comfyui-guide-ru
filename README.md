# Ночная почта · практикум ComfyUI на русском

[**Читать онлайн**](https://choochelol.github.io/comfyui-guide-ru/) · [Скачать для офлайн-чтения](https://github.com/ChooChelol/comfyui-guide-ru/releases/download/v1.0/START.html) · [Полный архив](https://github.com/ChooChelol/comfyui-guide-ru/releases/download/v1.0/ComfyUI-Workshop-RU-1.0.zip) · [Первые четыре урока](https://github.com/ChooChelol/comfyui-guide-ru/releases/download/v1.0/NightPost-Start-RU-1.0.zip)

Сначала вы сохраните одноцветный PNG без модели. Затем соберёте открытку с киоском под дождём и проверите, как на результат влияют текст, маски и настройки сэмплера. Дальше можно выбрать свой [маршрут](workshop/ROUTES.md): от обработки фотографий до видео, звука, 3D или собственной ноды.

| [Схема урока 00.06](workshop/book/workflows/00/00.06.json) | [Открытка из примера](workshop/book/examples/00.06.png) |
|:---:|:---:|
| [![Схема SDXL в редакторе ComfyUI](workshop/book/guides/00.06-view.webp)](workshop/book/guides/00.06-view.webp) | [![Освещённый киоск на мокрой улице](workshop/book/plates/00.06-1.webp)](workshop/book/examples/00.06.png) |

## С чего начать

1. Откройте [первый практический урок](https://choochelol.github.io/comfyui-guide-ru/#00.03) прямо в браузере. Если ComfyUI ещё не установлен, начните с [выбора установки](https://choochelol.github.io/comfyui-guide-ru/#00.01). Для чтения без интернета сохраните `START.html` из [релиза 1.0](https://github.com/ChooChelol/comfyui-guide-ru/releases/tag/v1.0).
2. В уроке 00.03 нажмите **Скачать JSON** или возьмите `book/workflows/00/00.03.json` из архива. Перетащите файл в пустую вкладку ComfyUI, проверьте соединения `EmptyImage` с `PreviewImage` и `SaveImage`, нажмите **Run**.
3. В `output/NightPost/00-03/` появится бирюзовый PNG размером 640 × 384. Измените только ширину на 384 и повторите запуск. Если у вас уже есть полный чекпойнт SDXL, переходите к [открытке](workshop/book/lessons/00.06.md).

Заметки и прогресс хранятся в браузере. Чтобы перенести их между сайтом и офлайн-копией, в [журнале](https://choochelol.github.io/comfyui-guide-ru/#journal) скачайте JSON и импортируйте его в другой версии книги.

## Что внутри

- [235 уроков](workshop/LESSONS.md) в 17 главах и [19 маршрутов](workshop/ROUTES.md).
- [Справочник 166 типов нод](workshop/NODES.md), [рабочая тетрадь](workshop/WORKBOOK.md) и [учебные файлы](workshop/assets/).
- [231 схема](workshop/book/workflows/) и [27 карточек без Run](workshop/book/cards/). [В реестре](workshop/WORKFLOWS.csv) указаны модели, расширения и статус проверки каждого графа.

На стенде выполнены 202 схемы. Ещё 11 проверены только в редакторе, для 18 не хватало весов. [Условия проверок](workshop/CHECKS.md) · [Отчёт по исправлениям](NightPost-1.0-review.md).

**Веса моделей не входят в комплект.** Проверяйте источники расширений перед установкой. В [05.10](workshop/book/lessons/05.10.md) кнопка Run запускает обучение LoRA и запись файла. [Происхождение материалов и лицензии](workshop/SOURCES.md).

## Проверка и сборка

В клоне репозитория готовая книга находится в `workshop/START.html`. [Сборка веб-версии для GitHub Pages](web/README.md) не меняет этот файл. Для проверки неизменённой копии с Python 3.11+ выполните из корня репозитория:

```sh
cd workshop
python -B tools/handoff.py check .
```

Список [SHA256SUMS](SHA256SUMS) в корне относится к скачиваемым файлам релиза. [Список внутри workshop](workshop/SHA256SUMS) относится к содержимому полного архива после распаковки. [Как редактировать и пересобирать учебник](workshop/CONTRIBUTING.md).
