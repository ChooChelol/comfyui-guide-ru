# Ноды в схемах «Ночной почты»

[Начало](README.md) · [Уроки](LESSONS.md) · [Графы и ресурсы](WORKFLOWS.csv) · [Поиск в учебнике](START.html#nodes)

В этой книге встречается 166 классов. Это указатель по конкретным учебным файлам, а не каталог всех установленных расширений. Название класса в JSON может отличаться от подписи в интерфейсе. Индексы выходов начинаются с нуля. Для каждого класса ниже — назначение, первая проверка и связанные уроки. Отметку запуска ищите у конкретной схемы. Стороннее расширение не устанавливается из этого справочника.

[Вход, просмотр и запись](#group-1) · [Модели и адаптеры](#group-2) · [Текст, условия и управление](#group-3) · [Латент, шум и сэмплирование](#group-4) · [Пиксели, детали и масштаб](#group-5) · [Маски, композиция и дорисовка](#group-6) · [Видео, движение и контроль времени](#group-7) · [Звук и синхронизация](#group-8) · [Геометрия, материалы и камера](#group-9) · [Строки, локальная модель и данные](#group-10) · [Управление графом и собственные ноды](#group-11)

<a id="group-1"></a>
## Вход, просмотр и запись

### EmptyImage

Создаёт одноцветную картинку заданного размера. Нейросеть не участвует.

**Проверьте.** Поменяйте ширину. Если изменилось только превью, проверьте, откуда идёт провод в SaveImage.

Выходы: `[0] IMAGE`.

В уроках: [00.03](book/lessons/00.03.md), [00.04](book/lessons/00.04.md), [00.08](book/lessons/00.08.md), [01.04](book/lessons/01.04.md), [01.10](book/lessons/01.10.md), [01.12](book/lessons/01.12.md), [06.01](book/lessons/06.01.md), [06.04](book/lessons/06.04.md), [06.13](book/lessons/06.13.md), [08.10](book/lessons/08.10.md), [10.19](book/lessons/10.19.md), [12.02](book/lessons/12.02.md), [15.06](book/lessons/15.06.md), [15.08](book/lessons/15.08.md), [15.10](book/lessons/15.10.md), [15.15](book/lessons/15.15.md), [15.18](book/lessons/15.18.md), [16.02](book/lessons/16.02.md).

### GetImageSize

Возвращает ширину, высоту и количество изображений в пакете.

**Проверьте.** На квадрате легко перепутать оси. Для первой проверки возьмите неквадратную таблицу.

Выходы: `[0] width` · `INT`, `[1] height` · `INT`, `[2] batch_size` · `INT`.

В уроках: [14.10](book/lessons/14.10.md), [15.05](book/lessons/15.05.md).

### LoadImage

Читает изображение с сервера. Выдаёт пиксели и отдельную маску по прозрачности.

**Проверьте.** У непрозрачного рисунка маска может быть пустой. Для чёрно-белого PNG используйте один цветовой канал, например red через ImageToMask, а не прозрачность.

Выходы: `[0] IMAGE`, `[1] MASK`.

В уроках: [01.05](book/lessons/01.05.md), [02.06](book/lessons/02.06.md), [03.09](book/lessons/03.09.md), [04.09](book/lessons/04.09.md), [05.08](book/lessons/05.08.md), [05.10](book/lessons/05.10.md), [06.01](book/lessons/06.01.md), [06.02](book/lessons/06.02.md), [06.03](book/lessons/06.03.md), [06.04](book/lessons/06.04.md), [06.06](book/lessons/06.06.md), [06.07](book/lessons/06.07.md), [06.08](book/lessons/06.08.md), [06.09](book/lessons/06.09.md), [06.10](book/lessons/06.10.md), [06.11](book/lessons/06.11.md), [06.12](book/lessons/06.12.md), [06.13](book/lessons/06.13.md), [06.14](book/lessons/06.14.md), [06.15](book/lessons/06.15.md), [06.16](book/lessons/06.16.md), [06.17](book/lessons/06.17.md), [06.18](book/lessons/06.18.md), [07.01](book/lessons/07.01.md), [07.02](book/lessons/07.02.md), [07.03](book/lessons/07.03.md), [07.04](book/lessons/07.04.md), [07.05](book/lessons/07.05.md), [07.06](book/lessons/07.06.md), [07.07](book/lessons/07.07.md), [07.08](book/lessons/07.08.md), [07.09](book/lessons/07.09.md), [07.10](book/lessons/07.10.md), [07.12](book/lessons/07.12.md), [07.13](book/lessons/07.13.md), [08.01](book/lessons/08.01.md), [08.02](book/lessons/08.02.md), [08.03](book/lessons/08.03.md), [08.04](book/lessons/08.04.md), [08.07](book/lessons/08.07.md), [08.08](book/lessons/08.08.md), [08.09](book/lessons/08.09.md), [08.10](book/lessons/08.10.md), [08.11](book/lessons/08.11.md), [08.13](book/lessons/08.13.md), [08.14](book/lessons/08.14.md), [09.01](book/lessons/09.01.md), [09.05](book/lessons/09.05.md), [09.06](book/lessons/09.06.md), [09.10](book/lessons/09.10.md), [10.01](book/lessons/10.01.md), [10.05](book/lessons/10.05.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md), [11.08](book/lessons/11.08.md), [12.02](book/lessons/12.02.md), [12.03](book/lessons/12.03.md), [12.04](book/lessons/12.04.md), [12.07](book/lessons/12.07.md), [12.10](book/lessons/12.10.md), [12.11](book/lessons/12.11.md), [13.06](book/lessons/13.06.md), [14.12](book/lessons/14.12.md), [15.01](book/lessons/15.01.md), [15.02](book/lessons/15.02.md), [15.03](book/lessons/15.03.md), [15.04](book/lessons/15.04.md), [15.05](book/lessons/15.05.md), [15.07](book/lessons/15.07.md), [15.09](book/lessons/15.09.md), [15.11](book/lessons/15.11.md), [15.12](book/lessons/15.12.md), [15.16](book/lessons/15.16.md), [15.19](book/lessons/15.19.md), [16.02](book/lessons/16.02.md), [16.03](book/lessons/16.03.md), [16.04](book/lessons/16.04.md), [16.06](book/lessons/16.06.md), [16.08](book/lessons/16.08.md).

### LoadLatent

Читает сохранённое латентное представление без нового кодирования рисунка.

**Проверьте.** Проверьте семейство и форму тензора. Один файл не восстанавливает промпт, точку продолжения и настройки сэмплера.

Выходы: `[0] LATENT`.

В уроках: [02.14](book/lessons/02.14.md).

### PreviewAny

Показывает переданное значение, например строку, число или форму данных, если тип поддерживается.

**Проверьте.** Не принимайте отображаемый текст за сохранённый документ. Для отдельного файла используйте подходящую выходную ноду.

Выходы: `[0] STRING`.

В уроках: [05.10](book/lessons/05.10.md), [10.01](book/lessons/10.01.md), [13.01](book/lessons/13.01.md), [13.02](book/lessons/13.02.md), [13.03](book/lessons/13.03.md), [13.04](book/lessons/13.04.md), [13.05](book/lessons/13.05.md), [13.06](book/lessons/13.06.md), [13.07](book/lessons/13.07.md), [13.09](book/lessons/13.09.md), [13.10](book/lessons/13.10.md), [14.10](book/lessons/14.10.md), [15.05](book/lessons/15.05.md), [15.15](book/lessons/15.15.md), [15.17](book/lessons/15.17.md), [15.18](book/lessons/15.18.md), [16.08](book/lessons/16.08.md).

### PreviewImage

Показывает пиксели в редакторе через временный результат.

**Проверьте.** Нужна постоянная копия — проведите ещё одну линию от того же источника в SaveImage. Не ищите выход у самого превью.

Выходы: `[0] images` · `IMAGE`.

В уроках: [00.03](book/lessons/00.03.md), [00.04](book/lessons/00.04.md), [00.08](book/lessons/00.08.md), [01.04](book/lessons/01.04.md), [03.09](book/lessons/03.09.md), [06.04](book/lessons/06.04.md), [06.06](book/lessons/06.06.md), [06.10](book/lessons/06.10.md), [06.14](book/lessons/06.14.md), [08.08](book/lessons/08.08.md), [08.09](book/lessons/08.09.md), [10.08](book/lessons/10.08.md), [10.17](book/lessons/10.17.md), [10.19](book/lessons/10.19.md), [15.08](book/lessons/15.08.md).

### SaveImage

Записывает переданный IMAGE в выходной каталог сервера. У пакета может быть несколько файлов.

**Проверьте.** Расположение задаёт filename_prefix. Проверьте свежий файл и размер, а не только уменьшенную картинку на холсте.

Выходы: `[0] images` · `IMAGE`.

В уроках: [00.03](book/lessons/00.03.md), [00.04](book/lessons/00.04.md), [00.06](book/lessons/00.06.md), [00.07](book/lessons/00.07.md), [00.08](book/lessons/00.08.md), [00.10](book/lessons/00.10.md), [00.11](book/lessons/00.11.md), [01.01](book/lessons/01.01.md), [01.02](book/lessons/01.02.md), [01.03](book/lessons/01.03.md), [01.04](book/lessons/01.04.md), [01.05](book/lessons/01.05.md), [01.06](book/lessons/01.06.md), [01.07](book/lessons/01.07.md), [01.08](book/lessons/01.08.md), [01.09](book/lessons/01.09.md), [01.10](book/lessons/01.10.md), [01.11](book/lessons/01.11.md), [01.12](book/lessons/01.12.md), [01.13](book/lessons/01.13.md), [02.01](book/lessons/02.01.md), [02.02](book/lessons/02.02.md), [02.03](book/lessons/02.03.md), [02.04](book/lessons/02.04.md), [02.05](book/lessons/02.05.md), [02.06](book/lessons/02.06.md), [02.07](book/lessons/02.07.md), [02.08](book/lessons/02.08.md), [02.09](book/lessons/02.09.md), [02.10](book/lessons/02.10.md), [02.11](book/lessons/02.11.md), [02.12](book/lessons/02.12.md), [02.13](book/lessons/02.13.md), [02.14](book/lessons/02.14.md), [03.01](book/lessons/03.01.md), [03.02](book/lessons/03.02.md), [03.03](book/lessons/03.03.md), [03.04](book/lessons/03.04.md), [03.05](book/lessons/03.05.md), [03.06](book/lessons/03.06.md), [03.07](book/lessons/03.07.md), [03.08](book/lessons/03.08.md), [03.09](book/lessons/03.09.md), [03.10](book/lessons/03.10.md), [03.11](book/lessons/03.11.md), [03.12](book/lessons/03.12.md), [03.13](book/lessons/03.13.md), [03.14](book/lessons/03.14.md), [03.15](book/lessons/03.15.md), [04.02](book/lessons/04.02.md), [04.03](book/lessons/04.03.md), [04.04](book/lessons/04.04.md), [04.05](book/lessons/04.05.md), [04.06](book/lessons/04.06.md), [04.07](book/lessons/04.07.md), [04.08](book/lessons/04.08.md), [04.09](book/lessons/04.09.md), [04.10](book/lessons/04.10.md), [04.11](book/lessons/04.11.md), [04.12](book/lessons/04.12.md), [04.15](book/lessons/04.15.md), [04.16](book/lessons/04.16.md), [05.01](book/lessons/05.01.md), [05.02](book/lessons/05.02.md), [05.03](book/lessons/05.03.md), [05.04](book/lessons/05.04.md), [05.05](book/lessons/05.05.md), [05.06](book/lessons/05.06.md), [05.08](book/lessons/05.08.md), [05.12](book/lessons/05.12.md), [06.01](book/lessons/06.01.md), [06.02](book/lessons/06.02.md), [06.03](book/lessons/06.03.md), [06.04](book/lessons/06.04.md), [06.05](book/lessons/06.05.md), [06.06](book/lessons/06.06.md), [06.07](book/lessons/06.07.md), [06.08](book/lessons/06.08.md), [06.09](book/lessons/06.09.md), [06.10](book/lessons/06.10.md), [06.11](book/lessons/06.11.md), [06.12](book/lessons/06.12.md), [06.13](book/lessons/06.13.md), [06.14](book/lessons/06.14.md), [06.15](book/lessons/06.15.md), [06.16](book/lessons/06.16.md), [06.17](book/lessons/06.17.md), [06.18](book/lessons/06.18.md), [07.01](book/lessons/07.01.md), [07.02](book/lessons/07.02.md), [07.03](book/lessons/07.03.md), [07.04](book/lessons/07.04.md), [07.05](book/lessons/07.05.md), [07.06](book/lessons/07.06.md), [07.07](book/lessons/07.07.md), [07.08](book/lessons/07.08.md), [07.09](book/lessons/07.09.md), [07.10](book/lessons/07.10.md), [07.11](book/lessons/07.11.md), [07.12](book/lessons/07.12.md), [07.13](book/lessons/07.13.md), [08.01](book/lessons/08.01.md), [08.02](book/lessons/08.02.md), [08.03](book/lessons/08.03.md), [08.04](book/lessons/08.04.md), [08.05](book/lessons/08.05.md), [08.06](book/lessons/08.06.md), [08.07](book/lessons/08.07.md), [08.08](book/lessons/08.08.md), [08.09](book/lessons/08.09.md), [08.10](book/lessons/08.10.md), [08.11](book/lessons/08.11.md), [08.12](book/lessons/08.12.md), [08.13](book/lessons/08.13.md), [08.14](book/lessons/08.14.md), [09.01](book/lessons/09.01.md), [09.02](book/lessons/09.02.md), [09.03](book/lessons/09.03.md), [09.04](book/lessons/09.04.md), [09.05](book/lessons/09.05.md), [09.06](book/lessons/09.06.md), [09.07](book/lessons/09.07.md), [09.08](book/lessons/09.08.md), [09.09](book/lessons/09.09.md), [09.10](book/lessons/09.10.md), [09.11](book/lessons/09.11.md), [10.01](book/lessons/10.01.md), [10.03](book/lessons/10.03.md), [10.08](book/lessons/10.08.md), [10.10](book/lessons/10.10.md), [10.11](book/lessons/10.11.md), [10.13](book/lessons/10.13.md), [10.14](book/lessons/10.14.md), [10.17](book/lessons/10.17.md), [10.19](book/lessons/10.19.md), [12.01](book/lessons/12.01.md), [12.02](book/lessons/12.02.md), [12.05](book/lessons/12.05.md), [12.06](book/lessons/12.06.md), [12.07](book/lessons/12.07.md), [12.08](book/lessons/12.08.md), [12.10](book/lessons/12.10.md), [12.11](book/lessons/12.11.md), [13.08](book/lessons/13.08.md), [13.11](book/lessons/13.11.md), [14.02](book/lessons/14.02.md), [14.03](book/lessons/14.03.md), [14.04](book/lessons/14.04.md), [14.05](book/lessons/14.05.md), [14.09](book/lessons/14.09.md), [14.10](book/lessons/14.10.md), [14.11](book/lessons/14.11.md), [14.12](book/lessons/14.12.md), [14.15](book/lessons/14.15.md), [15.01](book/lessons/15.01.md), [15.02](book/lessons/15.02.md), [15.03](book/lessons/15.03.md), [15.04](book/lessons/15.04.md), [15.05](book/lessons/15.05.md), [15.06](book/lessons/15.06.md), [15.07](book/lessons/15.07.md), [15.08](book/lessons/15.08.md), [15.09](book/lessons/15.09.md), [15.10](book/lessons/15.10.md), [15.11](book/lessons/15.11.md), [15.12](book/lessons/15.12.md), [15.16](book/lessons/15.16.md), [15.19](book/lessons/15.19.md), [16.02](book/lessons/16.02.md), [16.03](book/lessons/16.03.md), [16.04](book/lessons/16.04.md), [16.06](book/lessons/16.06.md), [16.07](book/lessons/16.07.md), [16.08](book/lessons/16.08.md), [16.09](book/lessons/16.09.md).

### SaveLatent

Записывает LATENT для дальнейшей обработки без промежуточного PNG.

**Проверьте.** Для паузы между проходами отдельно запишите шаг, расписание, seed и режим остаточного шума.

Выходы: `[0] samples` · `LATENT`.

В уроках: [02.14](book/lessons/02.14.md).

### SaveText

Сохраняет строку в выбранном формате на стороне сервера.

**Проверьте.** Прочитайте фактический файл: вводная фраза модели и служебные пояснения испортят чистый промпт.

Выходы: `[0] text` · `STRING`.

В уроках: [13.01](book/lessons/13.01.md), [13.02](book/lessons/13.02.md), [13.03](book/lessons/13.03.md), [13.04](book/lessons/13.04.md), [13.05](book/lessons/13.05.md), [13.06](book/lessons/13.06.md), [13.07](book/lessons/13.07.md), [13.09](book/lessons/13.09.md), [13.10](book/lessons/13.10.md), [16.08](book/lessons/16.08.md).

<a id="group-2"></a>
## Модели и адаптеры

### CheckpointLoaderSimple

Из полного чекпойнта получает модель, текстовый энкодер и VAE, если они есть внутри.

**Проверьте.** Для обычного SDXL проследите три независимых пути. Один файл диффузионной модели не обязан содержать все компоненты.

Выходы: `[0] MODEL`, `[1] CLIP`, `[2] VAE`.

В уроках: [00.06](book/lessons/00.06.md), [00.07](book/lessons/00.07.md), [00.10](book/lessons/00.10.md), [00.11](book/lessons/00.11.md), [01.01](book/lessons/01.01.md), [01.02](book/lessons/01.02.md), [01.03](book/lessons/01.03.md), [01.04](book/lessons/01.04.md), [01.05](book/lessons/01.05.md), [01.06](book/lessons/01.06.md), [01.07](book/lessons/01.07.md), [01.08](book/lessons/01.08.md), [01.09](book/lessons/01.09.md), [01.11](book/lessons/01.11.md), [01.13](book/lessons/01.13.md), [02.01](book/lessons/02.01.md), [02.02](book/lessons/02.02.md), [02.03](book/lessons/02.03.md), [02.04](book/lessons/02.04.md), [02.05](book/lessons/02.05.md), [02.06](book/lessons/02.06.md), [02.07](book/lessons/02.07.md), [02.08](book/lessons/02.08.md), [02.09](book/lessons/02.09.md), [02.10](book/lessons/02.10.md), [02.11](book/lessons/02.11.md), [02.12](book/lessons/02.12.md), [02.13](book/lessons/02.13.md), [02.14](book/lessons/02.14.md), [03.01](book/lessons/03.01.md), [03.02](book/lessons/03.02.md), [03.03](book/lessons/03.03.md), [03.04](book/lessons/03.04.md), [03.05](book/lessons/03.05.md), [03.06](book/lessons/03.06.md), [03.07](book/lessons/03.07.md), [03.08](book/lessons/03.08.md), [03.09](book/lessons/03.09.md), [03.10](book/lessons/03.10.md), [03.11](book/lessons/03.11.md), [03.12](book/lessons/03.12.md), [03.13](book/lessons/03.13.md), [03.14](book/lessons/03.14.md), [03.15](book/lessons/03.15.md), [04.02](book/lessons/04.02.md), [04.03](book/lessons/04.03.md), [04.04](book/lessons/04.04.md), [04.05](book/lessons/04.05.md), [04.07](book/lessons/04.07.md), [04.15](book/lessons/04.15.md), [04.16](book/lessons/04.16.md), [05.01](book/lessons/05.01.md), [05.02](book/lessons/05.02.md), [05.03](book/lessons/05.03.md), [05.04](book/lessons/05.04.md), [05.05](book/lessons/05.05.md), [05.06](book/lessons/05.06.md), [05.10](book/lessons/05.10.md), [05.12](book/lessons/05.12.md), [06.02](book/lessons/06.02.md), [06.07](book/lessons/06.07.md), [06.08](book/lessons/06.08.md), [06.09](book/lessons/06.09.md), [06.10](book/lessons/06.10.md), [06.11](book/lessons/06.11.md), [06.15](book/lessons/06.15.md), [06.17](book/lessons/06.17.md), [06.18](book/lessons/06.18.md), [07.03](book/lessons/07.03.md), [08.04](book/lessons/08.04.md), [08.05](book/lessons/08.05.md), [08.06](book/lessons/08.06.md), [08.07](book/lessons/08.07.md), [08.08](book/lessons/08.08.md), [08.09](book/lessons/08.09.md), [08.12](book/lessons/08.12.md), [09.02](book/lessons/09.02.md), [09.03](book/lessons/09.03.md), [09.04](book/lessons/09.04.md), [09.07](book/lessons/09.07.md), [09.08](book/lessons/09.08.md), [09.09](book/lessons/09.09.md), [09.11](book/lessons/09.11.md), [10.19](book/lessons/10.19.md), [11.05](book/lessons/11.05.md), [13.08](book/lessons/13.08.md), [13.11](book/lessons/13.11.md), [14.02](book/lessons/14.02.md), [14.03](book/lessons/14.03.md), [14.04](book/lessons/14.04.md), [14.05](book/lessons/14.05.md), [14.09](book/lessons/14.09.md), [14.11](book/lessons/14.11.md), [14.12](book/lessons/14.12.md), [14.15](book/lessons/14.15.md), [16.07](book/lessons/16.07.md), [16.08](book/lessons/16.08.md), [16.09](book/lessons/16.09.md).

### CLIPLoader

Загружает текстовый энкодер с настройкой под семейство. Тип CLIP в графе не означает одну архитектуру для всех файлов.

**Проверьте.** Проверьте и имя весов, и type. Успешный выбор файла в списке не подтверждает совместимость.

Выходы: `[0] CLIP`.

В уроках: [04.06](book/lessons/04.06.md), [04.09](book/lessons/04.09.md), [04.10](book/lessons/04.10.md), [04.11](book/lessons/04.11.md), [04.12](book/lessons/04.12.md), [10.05](book/lessons/10.05.md), [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md), [11.05](book/lessons/11.05.md), [11.08](book/lessons/11.08.md), [13.02](book/lessons/13.02.md), [13.06](book/lessons/13.06.md), [16.08](book/lessons/16.08.md).

### CLIPVisionEncode

Преобразует пиксели в признаки с помощью зрительного энкодера.

**Проверьте.** До кодирования проверьте кроп: можно потерять ручку сумки и искать ошибку не в том месте.

Выходы: `[0] CLIP_VISION_OUTPUT`.

В уроках: [12.03](book/lessons/12.03.md), [12.04](book/lessons/12.04.md).

### CLIPVisionLoader

Загружает зрительный энкодер для работы с изображением-условием.

**Проверьте.** От него идёт CLIP_VISION, а не текстовый CLIP. Проверьте семейство и ожидаемые визуальные признаки.

Выходы: `[0] CLIP_VISION`.

В уроках: [12.11](book/lessons/12.11.md).

### DualCLIPLoader

Собирает два совместимых энкодера в общий объект для кодирования текста.

**Проверьте.** Сверьте назначение слотов с рецептом модели. Два произвольных файла CLIP не образуют нужную пару.

Выходы: `[0] CLIP`.

В уроках: [04.08](book/lessons/04.08.md).

### FreeU_V2

Меняет вклад основных и пропускных признаков в поддерживаемых архитектурах через b1, b2, s1 и s2.

**Проверьте.** Проверьте вариант без патча и тот же seed с патчем. Не переносите коэффициенты на другую архитектуру без теста.

Выходы: `[0] MODEL`.

В уроках: [04.16](book/lessons/04.16.md).

### ImageOnlyCheckpointLoader

Открывает специализированный комплект для визуального условия. Порты рассчитаны на MODEL, CLIP_VISION и VAE.

**Проверьте.** Сверяйте, какие компоненты содержит именно этот чекпойнт. Не подключайте выход для зрения к обычному кодировщику текста.

Выходы: `[0] MODEL`, `[1] CLIP_VISION`, `[2] VAE`.

В уроках: [12.03](book/lessons/12.03.md), [12.04](book/lessons/12.04.md).

### LoraLoader

Подключает адаптер к модели и, если у адаптера есть такие веса, к текстовому энкодеру.

**Проверьте.** Проверьте оба выходных провода. Сравните с прямой базой и нулём по обеим силам, не меняя текст.

Выходы: `[0] MODEL`, `[1] CLIP`.

В уроках: [05.01](book/lessons/05.01.md), [05.02](book/lessons/05.02.md), [05.03](book/lessons/05.03.md), [05.04](book/lessons/05.04.md), [05.06](book/lessons/05.06.md), [05.12](book/lessons/05.12.md), [16.07](book/lessons/16.07.md).

### LoraLoaderModelOnly

Применяет совместимые изменения LoRA только к MODEL, без ветки CLIP.

**Проверьте.** Убедитесь, что все текстовые условия используют исходный энкодер. Наличие триггерного слова само по себе адаптер не включает.

Выходы: `[0] MODEL`.

В уроках: [04.06](book/lessons/04.06.md), [04.11](book/lessons/04.11.md), [05.02](book/lessons/05.02.md), [05.05](book/lessons/05.05.md).

### ModelMergeSimple

Смешивает совместимые параметры диффузионной части двух моделей. Это не наложение готовых картинок.

**Проверьте.** На этом стенде при ratio 1 остаётся вклад первой модели, при 0 берётся вторая для совпавших ключей. Энкодер и VAE проверяйте отдельно.

Выходы: `[0] MODEL`.

В уроках: [04.15](book/lessons/04.15.md).

### ModelSamplingAuraFlow

Настраивает режим сэмплирования и сдвиг для поддерживаемых моделей потока.

**Проверьте.** Поле sampling и значение shift берите из согласованной схемы. Не используйте эту ноду как конвертер весов.

Выходы: `[0] MODEL`.

В уроках: [04.12](book/lessons/04.12.md), [12.03](book/lessons/12.03.md), [12.04](book/lessons/12.04.md).

### ModelSamplingSD3

Настраивает способ сэмплирования и сдвиг шумового расписания для совместимой модели.

**Проверьте.** Проверьте shift в рецепте именно вашей версии. CFG отвечает за другое и не заменяет эту настройку.

Выходы: `[0] MODEL`.

В уроках: [10.05](book/lessons/10.05.md), [11.08](book/lessons/11.08.md).

### QwenImage21Cache

Выбирает устройство и формат KV-кэша Qwen-Image 2.1.

**Проверьте.** Не путайте с кэшем завершённых нод ComfyUI. Сравнивайте повторные вычисления одного размера и контролируйте память.

Выходы: `[0] MODEL`.

В уроках: [04.10](book/lessons/04.10.md).

### SaveLoRA

Записывает объект LORA_MODEL, например результат обучающей ноды.

**Проверьте.** Проверьте уникальный префикс и версию базы. Для оценки сохранённого адаптера вернитесь к контрольным кадрам, не к обучающим.

Нет выходных портов для следующей ноды.

В уроках: [05.10](book/lessons/05.10.md).

### TrainLoraNode

Обучает адаптер на переданных латентах и условиях. Возвращает модель адаптера, сведения о потерях и число шагов.

**Проверьте.** Не нажимайте Run для осмотра. Сначала проверьте права на материал, отделите контрольные серии, оцените память и выберите отдельную среду.

Выходы: `[0] lora` · `LORA_MODEL`, `[1] loss_map` · `LOSS_MAP`, `[2] steps` · `INT`.

В уроках: [05.10](book/lessons/05.10.md).

### UNETLoader

Загружает отдельную диффузионную модель. Название класса сохраняется и для ряда трансформеров.

**Проверьте.** Если на выходе только MODEL, найдите требуемые текстовый энкодер и VAE в инструкции к конкретному семейству.

Выходы: `[0] MODEL`.

В уроках: [04.06](book/lessons/04.06.md), [04.08](book/lessons/04.08.md), [04.09](book/lessons/04.09.md), [04.10](book/lessons/04.10.md), [04.11](book/lessons/04.11.md), [04.12](book/lessons/04.12.md), [10.05](book/lessons/10.05.md), [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md), [11.08](book/lessons/11.08.md), [12.11](book/lessons/12.11.md).

### VAELoader

Загружает отдельный кодировщик и декодировщик латентного пространства.

**Проверьте.** Проверяйте назначение VAE: изображение, аудио и видео не взаимозаменяемы даже при одинаковом названии порта.

Выходы: `[0] VAE`.

В уроках: [04.06](book/lessons/04.06.md), [04.08](book/lessons/04.08.md), [04.09](book/lessons/04.09.md), [04.10](book/lessons/04.10.md), [04.11](book/lessons/04.11.md), [04.12](book/lessons/04.12.md), [10.05](book/lessons/10.05.md), [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md), [11.08](book/lessons/11.08.md), [12.11](book/lessons/12.11.md).

<a id="group-3"></a>
## Текст, условия и управление

### Canny

Ищет границы по двум порогам и выдаёт изображение контуров.

**Проверьте.** Проверьте карту до генерации. Избыточный шум даёт сеть мелких линий, высокий порог может убрать тонкий ремешок.

Выходы: `[0] IMAGE`.

В уроках: [07.01](book/lessons/07.01.md), [07.02](book/lessons/07.02.md), [07.03](book/lessons/07.03.md), [07.12](book/lessons/07.12.md), [10.10](book/lessons/10.10.md).

### CLIPSetLastLayer

Меняет слой, с которого совместимый текстовый энкодер отдаёт признаки.

**Проверьте.** Для A/B подключите изменённый CLIP к обеим текстовым веткам. Сравнивайте с прямым соединением, а не с другим чекпойнтом.

Выходы: `[0] CLIP`.

В уроках: [03.14](book/lessons/03.14.md).

### CLIPTextEncode

Кодирует строку в условие с помощью переданного текстового энкодера.

**Проверьте.** Одна и та же нода обслуживает позитив и негатив. Роль определяется тем, в какой вход сэмплера приходит провод.

Выходы: `[0] CONDITIONING`.

В уроках: [00.06](book/lessons/00.06.md), [00.07](book/lessons/00.07.md), [00.10](book/lessons/00.10.md), [00.11](book/lessons/00.11.md), [01.01](book/lessons/01.01.md), [01.02](book/lessons/01.02.md), [01.03](book/lessons/01.03.md), [01.04](book/lessons/01.04.md), [01.06](book/lessons/01.06.md), [01.07](book/lessons/01.07.md), [01.08](book/lessons/01.08.md), [01.09](book/lessons/01.09.md), [01.11](book/lessons/01.11.md), [01.13](book/lessons/01.13.md), [02.01](book/lessons/02.01.md), [02.02](book/lessons/02.02.md), [02.03](book/lessons/02.03.md), [02.04](book/lessons/02.04.md), [02.05](book/lessons/02.05.md), [02.06](book/lessons/02.06.md), [02.07](book/lessons/02.07.md), [02.08](book/lessons/02.08.md), [02.09](book/lessons/02.09.md), [02.10](book/lessons/02.10.md), [02.11](book/lessons/02.11.md), [02.12](book/lessons/02.12.md), [02.13](book/lessons/02.13.md), [02.14](book/lessons/02.14.md), [03.01](book/lessons/03.01.md), [03.02](book/lessons/03.02.md), [03.03](book/lessons/03.03.md), [03.04](book/lessons/03.04.md), [03.05](book/lessons/03.05.md), [03.06](book/lessons/03.06.md), [03.07](book/lessons/03.07.md), [03.08](book/lessons/03.08.md), [03.09](book/lessons/03.09.md), [03.10](book/lessons/03.10.md), [03.11](book/lessons/03.11.md), [03.12](book/lessons/03.12.md), [03.13](book/lessons/03.13.md), [03.14](book/lessons/03.14.md), [03.15](book/lessons/03.15.md), [04.02](book/lessons/04.02.md), [04.04](book/lessons/04.04.md), [04.05](book/lessons/04.05.md), [04.06](book/lessons/04.06.md), [04.07](book/lessons/04.07.md), [04.09](book/lessons/04.09.md), [04.11](book/lessons/04.11.md), [04.12](book/lessons/04.12.md), [04.15](book/lessons/04.15.md), [04.16](book/lessons/04.16.md), [05.01](book/lessons/05.01.md), [05.02](book/lessons/05.02.md), [05.03](book/lessons/05.03.md), [05.04](book/lessons/05.04.md), [05.05](book/lessons/05.05.md), [05.06](book/lessons/05.06.md), [05.10](book/lessons/05.10.md), [05.12](book/lessons/05.12.md), [06.02](book/lessons/06.02.md), [06.07](book/lessons/06.07.md), [06.08](book/lessons/06.08.md), [06.09](book/lessons/06.09.md), [06.10](book/lessons/06.10.md), [06.11](book/lessons/06.11.md), [06.15](book/lessons/06.15.md), [06.17](book/lessons/06.17.md), [07.03](book/lessons/07.03.md), [08.04](book/lessons/08.04.md), [08.05](book/lessons/08.05.md), [08.06](book/lessons/08.06.md), [08.07](book/lessons/08.07.md), [08.08](book/lessons/08.08.md), [08.09](book/lessons/08.09.md), [08.12](book/lessons/08.12.md), [09.02](book/lessons/09.02.md), [09.03](book/lessons/09.03.md), [09.04](book/lessons/09.04.md), [09.07](book/lessons/09.07.md), [09.08](book/lessons/09.08.md), [09.09](book/lessons/09.09.md), [09.11](book/lessons/09.11.md), [10.05](book/lessons/10.05.md), [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md), [11.05](book/lessons/11.05.md), [11.08](book/lessons/11.08.md), [13.08](book/lessons/13.08.md), [13.11](book/lessons/13.11.md), [14.02](book/lessons/14.02.md), [14.03](book/lessons/14.03.md), [14.04](book/lessons/14.04.md), [14.05](book/lessons/14.05.md), [14.09](book/lessons/14.09.md), [14.11](book/lessons/14.11.md), [14.15](book/lessons/14.15.md), [16.07](book/lessons/16.07.md), [16.08](book/lessons/16.08.md), [16.09](book/lessons/16.09.md).

### CLIPTextEncodeFlux

Подготавливает тексты и параметр guidance для совместимого варианта FLUX.

**Проверьте.** Встроенное guidance не равно внешнему CFG. Сверьте, требует ли ваша версия модели именно эту ноду.

Выходы: `[0] CONDITIONING`.

В уроках: [04.08](book/lessons/04.08.md).

### CLIPTextEncodeSDXL

Кодирует текст для ветвей SDXL и передаёт сведения о размере, обрезке и цели.

**Проверьте.** Поля target_width и target_height не меняют форму пустого латента. Сначала задайте согласованную геометрию.

Выходы: `[0] CONDITIONING`.

В уроках: [04.03](book/lessons/04.03.md).

### ConditioningAverage

Смешивает кодированные признаки условий с коэффициентом conditioning_to_strength.

**Проверьте.** Проверьте края шкалы и середину. Это не гарантия одинаковой видимости двух предметов или среднего цвета пикселей.

Выходы: `[0] CONDITIONING`.

В уроках: [03.07](book/lessons/03.07.md).

### ConditioningCombine

Собирает записи двух условий в общий список.

**Проверьте.** Не ждите арифметического среднего или закрепления предмета за краем кадра. Для этого нужны другие операции.

Выходы: `[0] CONDITIONING`.

В уроках: [03.07](book/lessons/03.07.md), [03.08](book/lessons/03.08.md), [03.09](book/lessons/03.09.md), [03.10](book/lessons/03.10.md), [09.09](book/lessons/09.09.md).

### ConditioningConcat

Дополняет последовательность токен-признаков условия признаками другого условия.

**Проверьте.** Это не склейка двух строк. Проверьте порядок и сравните с обычным текстом из двух фраз.

Выходы: `[0] CONDITIONING`.

В уроках: [03.07](book/lessons/03.07.md).

### ConditioningSetArea

Ограничивает применение условия прямоугольной областью.

**Проверьте.** Сверьте x, y, ширину и высоту с размером всего кадра. Граница области не равна гарантированной границе нарисованного объекта.

Выходы: `[0] CONDITIONING`.

В уроках: [03.08](book/lessons/03.08.md), [09.09](book/lessons/09.09.md).

### ConditioningSetMask

Назначает условию пространственную область через маску и силу.

**Проверьте.** Выведите маску рядом. Эта операция влияет на условие и не блокирует любые изменения вне белой части.

Выходы: `[0] CONDITIONING`.

В уроках: [03.09](book/lessons/03.09.md).

### ConditioningSetTimestepRange

Оставляет условие активным на части процесса сэмплирования.

**Проверьте.** Начало и конец — доли расписания, не секунды ролика. Сравните ранний и поздний интервалы одинаковой длины.

Выходы: `[0] CONDITIONING`.

В уроках: [03.10](book/lessons/03.10.md).

### ConditioningZeroOut

Обнуляет текстовые признаки условия, сохраняя подходящую структуру данных.

**Проверьте.** Не отождествляйте результат с кодированием пустой строки: у неё могут быть ненулевые признаки.

Выходы: `[0] CONDITIONING`.

В уроках: [04.06](book/lessons/04.06.md), [04.08](book/lessons/04.08.md), [04.09](book/lessons/04.09.md), [04.11](book/lessons/04.11.md), [04.12](book/lessons/04.12.md).

### ControlNetApplyAdvanced

Добавляет структурный контроль к положительному и отрицательному условиям с заданными силой и интервалом.

**Проверьте.** Убедитесь, что в сэмплер приходят оба обновлённых выхода, а не исходные тексты. Контроль проверяйте на одной и той же карте.

Выходы: `[0] positive` · `CONDITIONING`, `[1] negative` · `CONDITIONING`.

В уроках: [07.03](book/lessons/07.03.md).

### ControlNetLoader

Загружает сеть структурного контроля отдельно от базовой модели.

**Проверьте.** Сверьте семейство базы и назначение сети: глубина, поза и края требуют соответствующих карт.

Выходы: `[0] CONTROL_NET`.

В уроках: [07.03](book/lessons/07.03.md).

### DWPreprocessor

Оценивает позу через DWPose и выбранные детекторы тела, лица или рук.

**Проверьте.** Используйте разрешённые изображения. Сравнивайте разметку с исходной фигурой, не с точностью совпадения костюма.

Выходы: `[0] IMAGE`, `[1] POSE_KEYPOINT`.

Пакет: `comfyui_controlnet_aux`. Сверьте его версию и происхождение до запуска.

В уроках: [07.06](book/lessons/07.06.md).

### OpenposePreprocessor

Строит карту позы по изображению через внешний пакет детекторов.

**Проверьте.** Проверьте, что суставы принадлежат одному человеку. До запуска уточните, не потребуются ли дополнительные загрузки.

Выходы: `[0] IMAGE`, `[1] POSE_KEYPOINT`.

Пакет: `comfyui_controlnet_aux`. Сверьте его версию и происхождение до запуска.

В уроках: [07.06](book/lessons/07.06.md).

### ReferenceLatent

Добавляет латент референса в данные условия для модели с поддержкой такого входа.

**Проверьте.** Не путайте с начальным latent_image. Проверьте согласованность VAE, масштаба и порядка нескольких референсов.

Выходы: `[0] CONDITIONING`.

В уроках: [04.09](book/lessons/04.09.md).

### TextEncodeQwenImage21

Подготавливает два условия и латент для Qwen-Image 2.1, в том числе в режиме правки по референсу.

**Проверьте.** При редактировании проверьте подключение VAE и изображения. Если размер задаёт пустой латент, посмотрите, какой провод реально попал в сэмплер.

Выходы: `[0] positive` · `CONDITIONING`, `[1] negative` · `CONDITIONING`, `[2] latent` · `LATENT`.

В уроках: [04.10](book/lessons/04.10.md).

<a id="group-4"></a>
## Латент, шум и сэмплирование

### BasicScheduler

Строит последовательность уровней шума по модели, выбранному расписанию, шагам и denoise.

**Проверьте.** Для полного прохода сравните длину и конечный ноль. Равномерные номера шагов не означают равные перепады sigma.

Выходы: `[0] SIGMAS`.

В уроках: [02.12](book/lessons/02.12.md).

### CFGGuider

Объединяет модель, два условия и масштаб CFG для раздельной схемы сэмплирования.

**Проверьте.** Проверьте позитив и негатив по проводам. При обычном CFG 1 отдельный негатив не влияет на результат.

Выходы: `[0] GUIDER`.

В уроках: [02.12](book/lessons/02.12.md), [04.09](book/lessons/04.09.md).

### EmptyFlux2LatentImage

Создаёт начальное представление для соответствующей схемы FLUX.2.

**Проверьте.** Сопоставьте ширину и высоту с настройками расписания. Латенты FLUX.1 и FLUX.2 не считайте одинаковыми по названию.

Выходы: `[0] LATENT`.

В уроках: [04.09](book/lessons/04.09.md).

### EmptyLatentImage

Задаёт пустое латентное полотно и размер пакета для совместимых моделей, в том числе обычного SDXL.

**Проверьте.** Размер указывается в пикселях целевой картинки. Сам начальный шум создаётся отдельно по seed.

Выходы: `[0] LATENT`.

В уроках: [00.06](book/lessons/00.06.md), [00.07](book/lessons/00.07.md), [00.10](book/lessons/00.10.md), [00.11](book/lessons/00.11.md), [01.01](book/lessons/01.01.md), [01.02](book/lessons/01.02.md), [01.03](book/lessons/01.03.md), [01.04](book/lessons/01.04.md), [01.06](book/lessons/01.06.md), [01.07](book/lessons/01.07.md), [01.08](book/lessons/01.08.md), [01.09](book/lessons/01.09.md), [01.11](book/lessons/01.11.md), [01.13](book/lessons/01.13.md), [02.01](book/lessons/02.01.md), [02.02](book/lessons/02.02.md), [02.03](book/lessons/02.03.md), [02.04](book/lessons/02.04.md), [02.05](book/lessons/02.05.md), [02.07](book/lessons/02.07.md), [02.08](book/lessons/02.08.md), [02.09](book/lessons/02.09.md), [02.10](book/lessons/02.10.md), [02.11](book/lessons/02.11.md), [02.12](book/lessons/02.12.md), [02.13](book/lessons/02.13.md), [02.14](book/lessons/02.14.md), [03.01](book/lessons/03.01.md), [03.02](book/lessons/03.02.md), [03.03](book/lessons/03.03.md), [03.04](book/lessons/03.04.md), [03.05](book/lessons/03.05.md), [03.06](book/lessons/03.06.md), [03.07](book/lessons/03.07.md), [03.08](book/lessons/03.08.md), [03.09](book/lessons/03.09.md), [03.10](book/lessons/03.10.md), [03.11](book/lessons/03.11.md), [03.12](book/lessons/03.12.md), [03.13](book/lessons/03.13.md), [03.14](book/lessons/03.14.md), [03.15](book/lessons/03.15.md), [04.02](book/lessons/04.02.md), [04.03](book/lessons/04.03.md), [04.04](book/lessons/04.04.md), [04.05](book/lessons/04.05.md), [04.15](book/lessons/04.15.md), [04.16](book/lessons/04.16.md), [05.01](book/lessons/05.01.md), [05.02](book/lessons/05.02.md), [05.03](book/lessons/05.03.md), [05.04](book/lessons/05.04.md), [05.05](book/lessons/05.05.md), [05.06](book/lessons/05.06.md), [05.12](book/lessons/05.12.md), [07.03](book/lessons/07.03.md), [08.05](book/lessons/08.05.md), [08.06](book/lessons/08.06.md), [08.12](book/lessons/08.12.md), [09.02](book/lessons/09.02.md), [09.03](book/lessons/09.03.md), [09.04](book/lessons/09.04.md), [09.07](book/lessons/09.07.md), [09.08](book/lessons/09.08.md), [09.09](book/lessons/09.09.md), [09.11](book/lessons/09.11.md), [13.08](book/lessons/13.08.md), [13.11](book/lessons/13.11.md), [14.02](book/lessons/14.02.md), [14.03](book/lessons/14.03.md), [14.04](book/lessons/14.04.md), [14.05](book/lessons/14.05.md), [14.09](book/lessons/14.09.md), [14.11](book/lessons/14.11.md), [14.15](book/lessons/14.15.md), [16.07](book/lessons/16.07.md), [16.08](book/lessons/16.08.md), [16.09](book/lessons/16.09.md).

### EmptySD3LatentImage

Создаёт пустой латент с формой, подходящей для SD3 и ряда родственных схем.

**Проверьте.** Не подменяйте обычным пустым латентом SDXL. Сверьте число каналов с архитектурой и VAE.

Выходы: `[0] LATENT`.

В уроках: [04.06](book/lessons/04.06.md), [04.07](book/lessons/04.07.md), [04.08](book/lessons/04.08.md), [04.11](book/lessons/04.11.md), [04.12](book/lessons/04.12.md).

### Flux2Scheduler

Формирует ряд SIGMAS для FLUX.2 с учётом геометрии и числа шагов.

**Проверьте.** Проверьте, что размеры соответствуют текущему целевому латенту, а не предыдущей картинке.

Выходы: `[0] SIGMAS`.

В уроках: [04.09](book/lessons/04.09.md).

### KSampler

Собирает модель, условия, шум и расписание в один процесс сэмплирования. Результат — латент.

**Проверьте.** Для чистого опыта меняйте одно поле. Убедитесь, что seed не меняется после Run, а к итоговому VAE идёт именно эта ветка.

Выходы: `[0] LATENT`.

В уроках: [00.06](book/lessons/00.06.md), [00.07](book/lessons/00.07.md), [00.10](book/lessons/00.10.md), [00.11](book/lessons/00.11.md), [01.01](book/lessons/01.01.md), [01.02](book/lessons/01.02.md), [01.03](book/lessons/01.03.md), [01.04](book/lessons/01.04.md), [01.06](book/lessons/01.06.md), [01.07](book/lessons/01.07.md), [01.08](book/lessons/01.08.md), [01.09](book/lessons/01.09.md), [01.11](book/lessons/01.11.md), [01.13](book/lessons/01.13.md), [02.01](book/lessons/02.01.md), [02.02](book/lessons/02.02.md), [02.03](book/lessons/02.03.md), [02.04](book/lessons/02.04.md), [02.05](book/lessons/02.05.md), [02.06](book/lessons/02.06.md), [02.07](book/lessons/02.07.md), [02.08](book/lessons/02.08.md), [02.09](book/lessons/02.09.md), [02.10](book/lessons/02.10.md), [02.13](book/lessons/02.13.md), [03.01](book/lessons/03.01.md), [03.02](book/lessons/03.02.md), [03.03](book/lessons/03.03.md), [03.04](book/lessons/03.04.md), [03.05](book/lessons/03.05.md), [03.06](book/lessons/03.06.md), [03.07](book/lessons/03.07.md), [03.08](book/lessons/03.08.md), [03.09](book/lessons/03.09.md), [03.10](book/lessons/03.10.md), [03.11](book/lessons/03.11.md), [03.12](book/lessons/03.12.md), [03.13](book/lessons/03.13.md), [03.14](book/lessons/03.14.md), [03.15](book/lessons/03.15.md), [04.02](book/lessons/04.02.md), [04.03](book/lessons/04.03.md), [04.05](book/lessons/04.05.md), [04.06](book/lessons/04.06.md), [04.07](book/lessons/04.07.md), [04.08](book/lessons/04.08.md), [04.10](book/lessons/04.10.md), [04.11](book/lessons/04.11.md), [04.12](book/lessons/04.12.md), [04.15](book/lessons/04.15.md), [04.16](book/lessons/04.16.md), [05.01](book/lessons/05.01.md), [05.02](book/lessons/05.02.md), [05.03](book/lessons/05.03.md), [05.04](book/lessons/05.04.md), [05.05](book/lessons/05.05.md), [05.06](book/lessons/05.06.md), [05.12](book/lessons/05.12.md), [06.02](book/lessons/06.02.md), [06.07](book/lessons/06.07.md), [06.08](book/lessons/06.08.md), [06.09](book/lessons/06.09.md), [06.10](book/lessons/06.10.md), [06.11](book/lessons/06.11.md), [06.15](book/lessons/06.15.md), [06.17](book/lessons/06.17.md), [07.03](book/lessons/07.03.md), [08.04](book/lessons/08.04.md), [08.05](book/lessons/08.05.md), [08.06](book/lessons/08.06.md), [08.08](book/lessons/08.08.md), [08.12](book/lessons/08.12.md), [09.02](book/lessons/09.02.md), [09.03](book/lessons/09.03.md), [09.04](book/lessons/09.04.md), [09.07](book/lessons/09.07.md), [09.08](book/lessons/09.08.md), [09.09](book/lessons/09.09.md), [09.11](book/lessons/09.11.md), [10.05](book/lessons/10.05.md), [11.05](book/lessons/11.05.md), [11.08](book/lessons/11.08.md), [12.03](book/lessons/12.03.md), [12.04](book/lessons/12.04.md), [12.11](book/lessons/12.11.md), [13.08](book/lessons/13.08.md), [13.11](book/lessons/13.11.md), [14.02](book/lessons/14.02.md), [14.03](book/lessons/14.03.md), [14.04](book/lessons/14.04.md), [14.05](book/lessons/14.05.md), [14.09](book/lessons/14.09.md), [14.11](book/lessons/14.11.md), [14.15](book/lessons/14.15.md), [16.07](book/lessons/16.07.md), [16.08](book/lessons/16.08.md), [16.09](book/lessons/16.09.md).

### KSamplerAdvanced

Даёт контроль начального шума, границ прохода и сохранения остаточного шума.

**Проверьте.** При продолжении проверьте общий план шагов, стык диапазонов и выключенное повторное добавление стартового шума.

Выходы: `[0] LATENT`.

В уроках: [02.11](book/lessons/02.11.md), [02.14](book/lessons/02.14.md), [04.04](book/lessons/04.04.md).

### KSamplerSelect

Выбирает алгоритм и отдаёт объект SAMPLER.

**Проверьте.** Сам объект не запускает вычисление. Подключите его к раздельному сэмплеру и не меняйте заодно расписание.

Выходы: `[0] SAMPLER`.

В уроках: [02.12](book/lessons/02.12.md), [04.09](book/lessons/04.09.md), [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md).

### LatentUpscale

Изменяет пространственный размер латента до декодирования.

**Проверьте.** Сравните с увеличением готовых пикселей. Новая форма не гарантирует новых правдоподобных деталей.

Выходы: `[0] LATENT`.

В уроках: [08.04](book/lessons/08.04.md).

### ManualSigmas

Превращает явно заданную последовательность чисел в SIGMAS.

**Проверьте.** Проверьте порядок, границы и запись дробных чисел. Не вставляйте расписание от другой модели как универсальное.

Выходы: `[0] SIGMAS`.

В уроках: [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md).

### RandomNoise

Создаёт источник шума с заданным seed для раздельного сэмплера.

**Проверьте.** Для двух проб используйте общий выход при одинаковой форме латента. Один номер не делает разные размеры одинаковым экспериментом.

Выходы: `[0] NOISE`.

В уроках: [02.12](book/lessons/02.12.md), [04.09](book/lessons/04.09.md), [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md).

### SamplerCustomAdvanced

Выполняет сэмплирование из отдельных источников шума, управления, алгоритма, уровней и латента.

**Проверьте.** Различайте output и denoised_output, особенно при промежуточной остановке с ненулевой sigma.

Выходы: `[0] output` · `LATENT`, `[1] denoised_output` · `LATENT`.

В уроках: [02.12](book/lessons/02.12.md), [04.09](book/lessons/04.09.md), [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md).

### SamplerEulerAncestral

Создаёт вариант Euler Ancestral с управлением добавляемым шумом.

**Проверьте.** В сравнении фиксируйте eta, s_noise и начальный seed. Дополнительная случайность отличает этот метод от обычного Euler.

Выходы: `[0] SAMPLER`.

В уроках: [10.09](book/lessons/10.09.md).

### VAEDecode

Переводит латент изображения в пиксели.

**Проверьте.** Проверьте, что samples идёт из нужной ветки и подключён совместимый VAE. Превью сэмплера не заменяет этот выход.

Выходы: `[0] IMAGE`.

В уроках: [00.06](book/lessons/00.06.md), [00.07](book/lessons/00.07.md), [00.10](book/lessons/00.10.md), [00.11](book/lessons/00.11.md), [01.01](book/lessons/01.01.md), [01.02](book/lessons/01.02.md), [01.03](book/lessons/01.03.md), [01.04](book/lessons/01.04.md), [01.05](book/lessons/01.05.md), [01.06](book/lessons/01.06.md), [01.07](book/lessons/01.07.md), [01.08](book/lessons/01.08.md), [01.09](book/lessons/01.09.md), [01.11](book/lessons/01.11.md), [01.13](book/lessons/01.13.md), [02.01](book/lessons/02.01.md), [02.02](book/lessons/02.02.md), [02.03](book/lessons/02.03.md), [02.04](book/lessons/02.04.md), [02.05](book/lessons/02.05.md), [02.06](book/lessons/02.06.md), [02.07](book/lessons/02.07.md), [02.08](book/lessons/02.08.md), [02.09](book/lessons/02.09.md), [02.10](book/lessons/02.10.md), [02.11](book/lessons/02.11.md), [02.12](book/lessons/02.12.md), [02.13](book/lessons/02.13.md), [02.14](book/lessons/02.14.md), [03.01](book/lessons/03.01.md), [03.02](book/lessons/03.02.md), [03.03](book/lessons/03.03.md), [03.04](book/lessons/03.04.md), [03.05](book/lessons/03.05.md), [03.06](book/lessons/03.06.md), [03.07](book/lessons/03.07.md), [03.08](book/lessons/03.08.md), [03.09](book/lessons/03.09.md), [03.10](book/lessons/03.10.md), [03.11](book/lessons/03.11.md), [03.12](book/lessons/03.12.md), [03.13](book/lessons/03.13.md), [03.14](book/lessons/03.14.md), [03.15](book/lessons/03.15.md), [04.02](book/lessons/04.02.md), [04.03](book/lessons/04.03.md), [04.04](book/lessons/04.04.md), [04.05](book/lessons/04.05.md), [04.06](book/lessons/04.06.md), [04.07](book/lessons/04.07.md), [04.08](book/lessons/04.08.md), [04.09](book/lessons/04.09.md), [04.10](book/lessons/04.10.md), [04.11](book/lessons/04.11.md), [04.12](book/lessons/04.12.md), [04.15](book/lessons/04.15.md), [04.16](book/lessons/04.16.md), [05.01](book/lessons/05.01.md), [05.02](book/lessons/05.02.md), [05.03](book/lessons/05.03.md), [05.04](book/lessons/05.04.md), [05.05](book/lessons/05.05.md), [05.06](book/lessons/05.06.md), [05.12](book/lessons/05.12.md), [06.02](book/lessons/06.02.md), [06.07](book/lessons/06.07.md), [06.08](book/lessons/06.08.md), [06.09](book/lessons/06.09.md), [06.10](book/lessons/06.10.md), [06.11](book/lessons/06.11.md), [06.15](book/lessons/06.15.md), [06.17](book/lessons/06.17.md), [06.18](book/lessons/06.18.md), [07.03](book/lessons/07.03.md), [08.04](book/lessons/08.04.md), [08.05](book/lessons/08.05.md), [08.06](book/lessons/08.06.md), [08.08](book/lessons/08.08.md), [08.12](book/lessons/08.12.md), [09.02](book/lessons/09.02.md), [09.03](book/lessons/09.03.md), [09.04](book/lessons/09.04.md), [09.07](book/lessons/09.07.md), [09.08](book/lessons/09.08.md), [09.09](book/lessons/09.09.md), [09.11](book/lessons/09.11.md), [10.05](book/lessons/10.05.md), [11.08](book/lessons/11.08.md), [13.08](book/lessons/13.08.md), [13.11](book/lessons/13.11.md), [14.02](book/lessons/14.02.md), [14.03](book/lessons/14.03.md), [14.04](book/lessons/14.04.md), [14.05](book/lessons/14.05.md), [14.09](book/lessons/14.09.md), [14.11](book/lessons/14.11.md), [14.12](book/lessons/14.12.md), [14.15](book/lessons/14.15.md), [16.07](book/lessons/16.07.md), [16.08](book/lessons/16.08.md), [16.09](book/lessons/16.09.md).

### VAEDecodeTiled

Декодирует по участкам с перекрытием, экономя рабочую память на этом этапе.

**Проверьте.** При одинаковом латенте проверьте стыки. Не приписывайте экономию памяти в декодере самому сэмплеру.

Выходы: `[0] IMAGE`.

В уроках: [08.06](book/lessons/08.06.md), [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md), [14.12](book/lessons/14.12.md).

### VAEEncode

Переводит пиксели в LATENT через VAE.

**Проверьте.** Для контроля сразу декодируйте тем же VAE. Небольшие потери возможны без участия сэмплера.

Выходы: `[0] LATENT`.

В уроках: [01.05](book/lessons/01.05.md), [02.06](book/lessons/02.06.md), [04.09](book/lessons/04.09.md), [05.10](book/lessons/05.10.md), [06.02](book/lessons/06.02.md), [06.08](book/lessons/06.08.md), [06.15](book/lessons/06.15.md), [06.17](book/lessons/06.17.md), [06.18](book/lessons/06.18.md), [08.04](book/lessons/08.04.md), [08.05](book/lessons/08.05.md), [08.12](book/lessons/08.12.md), [14.12](book/lessons/14.12.md).

<a id="group-5"></a>
## Пиксели, детали и масштаб

### AdjustBrightness

Изменяет яркость пикселей.

**Проверьте.** Сравните запас в светах до и после. Снижение яркости не восстановит фактуру уже выбеленного участка.

Выходы: `[0] images` · `IMAGE`.

В уроках: [08.11](book/lessons/08.11.md).

### BatchImagesNode

Собирает входы IMAGE в один пакет в порядке слотов.

**Проверьте.** До сборки приведите кадры к одной геометрии и проверьте видимые номера. Пакет ещё не задаёт частоту воспроизведения.

Выходы: `[0] IMAGE`.

В уроках: [10.01](book/lessons/10.01.md), [10.13](book/lessons/10.13.md), [15.05](book/lessons/15.05.md), [15.16](book/lessons/15.16.md).

### FaceDetailer

Сторонняя нода поиска лица, локальной перерисовки и возврата результата.

**Проверьте.** Проверьте область обнаружения и маску до оценки качества. Сравните идентичность персонажа, направление взгляда и шов.

Выходы: `[0] image` · `IMAGE`, `[1] cropped_refined` · `IMAGE`, `[2] cropped_enhanced_alpha` · `IMAGE`, `[3] mask` · `MASK`, `[4] detailer_pipe` · `DETAILER_PIPE`, `[5] cnet_images` · `IMAGE`.

Пакет: `ComfyUI-Impact-Pack`. Сверьте его версию и происхождение до запуска.

В уроках: [08.09](book/lessons/08.09.md).

### ImageAddNoise

Добавляет шум прямо к пикселям уже полученного изображения.

**Проверьте.** Оставьте отдельный чистый оригинал. Это не тот стартовый шум, который получает латентный сэмплер.

Выходы: `[0] IMAGE`.

В уроках: [08.11](book/lessons/08.11.md).

### ImageBlend

Смешивает два изображения по правилу blend_mode и доле blend_factor.

**Проверьте.** Сначала проверьте крайние доли и совпадение координат. Двойной контур часто вызван разным положением объекта.

Выходы: `[0] IMAGE`.

В уроках: [07.05](book/lessons/07.05.md), [07.08](book/lessons/07.08.md), [07.12](book/lessons/07.12.md), [07.13](book/lessons/07.13.md), [08.10](book/lessons/08.10.md), [10.19](book/lessons/10.19.md).

### ImageBlur

Размывает пиксели с заданными радиусом и характером фильтра.

**Проверьте.** Чтобы применить его к маске через IMAGE, переведите маску в оттенки серого, а затем верните один цветовой канал в MASK.

Выходы: `[0] IMAGE`.

В уроках: [06.05](book/lessons/06.05.md).

### ImageCrop

Вырезает прямоугольную часть изображения по координатам и размерам.

**Проверьте.** Сохраните x и y для возврата фрагмента на место. Не меняйте между операциями размер основы.

Выходы: `[0] IMAGE`.

В уроках: [06.10](book/lessons/06.10.md), [07.09](book/lessons/07.09.md), [07.10](book/lessons/07.10.md), [08.01](book/lessons/08.01.md), [08.08](book/lessons/08.08.md), [09.06](book/lessons/09.06.md).

### ImageFromBatch

Выбирает непрерывный фрагмент пакета IMAGE по начальному индексу и длине.

**Проверьте.** Для одного кадра укажите length 1. Индекс 0 — первая картинка, даже если на диске её имя заканчивается на 00001.

Выходы: `[0] IMAGE`.

В уроках: [01.11](book/lessons/01.11.md), [10.01](book/lessons/10.01.md), [10.03](book/lessons/10.03.md), [10.10](book/lessons/10.10.md), [10.11](book/lessons/10.11.md), [10.13](book/lessons/10.13.md), [10.14](book/lessons/10.14.md), [10.17](book/lessons/10.17.md), [10.19](book/lessons/10.19.md), [11.08](book/lessons/11.08.md), [14.10](book/lessons/14.10.md).

### ImageInvert

Меняет каждый цветовой канал на его дополнение до единицы.

**Проверьте.** Два последовательных инвертирования должны вернуть исходник с учётом точности. Это не поворот и не отражение.

Выходы: `[0] IMAGE`.

В уроках: [01.10](book/lessons/01.10.md), [07.04](book/lessons/07.04.md), [15.04](book/lessons/15.04.md), [15.16](book/lessons/15.16.md).

### ImageQuantize

Ограничивает палитру изображения заданным числом цветов.

**Проверьте.** Сравните один и тот же градиент с дизерингом и без него. Цветовая квантизация картинки не сжимает веса модели.

Выходы: `[0] IMAGE`.

В уроках: [08.14](book/lessons/08.14.md).

### ImageScale

Приводит изображение к заданным размерам выбранным методом интерполяции.

**Проверьте.** На круглой мишени проверьте, осталась ли она круглой. Изменение пропорций и центральная обрезка дают разные потери.

Выходы: `[0] IMAGE`.

В уроках: [04.09](book/lessons/04.09.md), [05.08](book/lessons/05.08.md), [05.10](book/lessons/05.10.md), [06.01](book/lessons/06.01.md), [06.10](book/lessons/06.10.md), [07.09](book/lessons/07.09.md), [08.04](book/lessons/08.04.md), [08.05](book/lessons/08.05.md), [08.08](book/lessons/08.08.md), [08.12](book/lessons/08.12.md), [08.13](book/lessons/08.13.md), [08.14](book/lessons/08.14.md), [10.05](book/lessons/10.05.md), [10.08](book/lessons/10.08.md), [12.10](book/lessons/12.10.md), [15.01](book/lessons/15.01.md), [15.02](book/lessons/15.02.md), [15.03](book/lessons/15.03.md), [15.05](book/lessons/15.05.md), [15.07](book/lessons/15.07.md), [15.09](book/lessons/15.09.md), [15.11](book/lessons/15.11.md), [15.12](book/lessons/15.12.md), [15.19](book/lessons/15.19.md).

### ImageScaleBy

Меняет размеры пиксельного изображения относительно исходных по коэффициенту.

**Проверьте.** Проверьте фактический размер через GetImageSize: дробный множитель требует округления.

Выходы: `[0] IMAGE`.

В уроках: [08.02](book/lessons/08.02.md), [08.03](book/lessons/08.03.md), [08.13](book/lessons/08.13.md), [08.14](book/lessons/08.14.md).

### ImageSharpen

Усиливает локальный контраст деталей.

**Проверьте.** На границе вывески ищите новый светлый ореол. Резкость не восстанавливает исчезнувшие буквы.

Выходы: `[0] IMAGE`.

В уроках: [08.11](book/lessons/08.11.md).

### ImageStitch

Ставит одну картинку рядом с другой в указанном направлении.

**Проверьте.** В сетке сравнений проверьте направление каждой пары и добавьте интервалы к итоговым размерам. Не потеряйте отдельные исходники.

Выходы: `[0] IMAGE`.

В уроках: [02.08](book/lessons/02.08.md), [07.07](book/lessons/07.07.md), [09.01](book/lessons/09.01.md), [09.10](book/lessons/09.10.md), [10.03](book/lessons/10.03.md), [12.10](book/lessons/12.10.md), [16.03](book/lessons/16.03.md).

### ImageUpscaleWithModel

Увеличивает готовые пиксели с помощью модели апскейла.

**Проверьте.** Проверьте полученный размер. Для честного сравнения приведите эталон интерполяцией к тому же разрешению.

Выходы: `[0] IMAGE`.

В уроках: [08.03](book/lessons/08.03.md).

### UltimateSDUpscale

Сторонняя нода увеличения и диффузионной доработки по участкам.

**Проверьте.** До большого прохода проверьте ветку на фрагменте. Ищите стыки, повтор деталей и смену формы у границ плиток.

Выходы: `[0] IMAGE`.

Пакет: `ComfyUI_UltimateSDUpscale`. Сверьте его версию и происхождение до запуска.

В уроках: [08.07](book/lessons/08.07.md).

### UltralyticsDetectorProvider

Поставляет детекторы из совместимых весов для последующей обработки объектов.

**Проверьте.** Проверьте назначение bbox и сегментации. Не загружайте произвольные файлы детектора из недоверенных источников.

Выходы: `[0] BBOX_DETECTOR`, `[1] SEGM_DETECTOR`.

Пакет: `ComfyUI-Impact-Subpack`. Сверьте его версию и происхождение до запуска.

В уроках: [08.09](book/lessons/08.09.md).

### UpscaleModelLoader

Загружает отдельную обученную модель увеличения.

**Проверьте.** Проверьте назначение, родной множитель и источник файла. Это другой ресурс, чем диффузионный чекпойнт.

Выходы: `[0] UPSCALE_MODEL`.

В уроках: [08.03](book/lessons/08.03.md), [08.07](book/lessons/08.07.md).

<a id="group-6"></a>
## Маски, композиция и дорисовка

### CropMask

Вырезает прямоугольник из маски.

**Проверьте.** Используйте те же координаты и размеры, что и у ImageCrop. Сдвиг легче заметить на контрастной пробной заливке.

Выходы: `[0] MASK`.

В уроках: [06.10](book/lessons/06.10.md), [08.08](book/lessons/08.08.md).

### DifferentialDiffusion

Меняет участие участков с разными уровнями маски в ходе денойзинга у совместимой модели.

**Проверьте.** Для проверки используйте плавную шкалу и контрольный проход без патча. Это не прозрачность слоя в графическом редакторе.

Выходы: `[0] MODEL`.

В уроках: [06.17](book/lessons/06.17.md).

### GrowMask

Сдвигает границу маски наружу или внутрь.

**Проверьте.** Сравните узкий ремень до и после сужения. Тонкая часть может исчезнуть ещё до сэмплирования.

Выходы: `[0] MASK`.

В уроках: [06.05](book/lessons/06.05.md).

### ImageCompositeMasked

Помещает источник поверх основы по маске в координатах x и y.

**Проверьте.** В чёрной области должен оставаться destination. Если важен фон, проверьте разность с оригиналом именно вне разрешённой области.

Выходы: `[0] IMAGE`.

В уроках: [06.01](book/lessons/06.01.md), [06.04](book/lessons/06.04.md), [06.06](book/lessons/06.06.md), [06.07](book/lessons/06.07.md), [06.09](book/lessons/06.09.md), [06.10](book/lessons/06.10.md), [06.11](book/lessons/06.11.md), [06.13](book/lessons/06.13.md), [06.14](book/lessons/06.14.md), [06.15](book/lessons/06.15.md), [06.16](book/lessons/06.16.md), [06.17](book/lessons/06.17.md), [06.18](book/lessons/06.18.md), [08.08](book/lessons/08.08.md), [08.10](book/lessons/08.10.md), [09.05](book/lessons/09.05.md), [10.19](book/lessons/10.19.md), [12.02](book/lessons/12.02.md), [16.02](book/lessons/16.02.md), [16.04](book/lessons/16.04.md), [16.06](book/lessons/16.06.md).

### ImagePadForOutpaint

Расширяет холст и готовит маску для заполнения новых полей.

**Проверьте.** Проверьте сторону расширения, старую границу и растушёвку. Поля ещё не содержат сгенерированного продолжения.

Выходы: `[0] IMAGE`, `[1] MASK`.

В уроках: [06.11](book/lessons/06.11.md).

### ImageToMask

Выделяет один канал изображения и отдаёт его как маску.

**Проверьте.** На нейтральной серой шкале красный, зелёный и синий совпадут. На цветной вывеске это разные выделения.

Выходы: `[0] MASK`.

В уроках: [03.09](book/lessons/03.09.md), [06.05](book/lessons/06.05.md), [06.10](book/lessons/06.10.md), [08.08](book/lessons/08.08.md).

### InpaintModelConditioning

Готовит два условия и латент для специализированной модели заполнения.

**Проверьте.** Проверьте, что используются оба новых выхода условий и совместимый чекпойнт. Обычная модель с маской — другой опыт.

Выходы: `[0] positive` · `CONDITIONING`, `[1] negative` · `CONDITIONING`, `[2] latent` · `LATENT`.

В уроках: [06.09](book/lessons/06.09.md).

### InvertMask

Меняет значения MASK по правилу 1 − m.

**Проверьте.** Сравните одну контрольную точку внутри и одну снаружи. Серое на уровне 0,5 останется серым.

Выходы: `[0] MASK`.

В уроках: [03.09](book/lessons/03.09.md), [06.03](book/lessons/06.03.md), [06.12](book/lessons/06.12.md), [06.13](book/lessons/06.13.md), [07.11](book/lessons/07.11.md), [12.02](book/lessons/12.02.md), [12.11](book/lessons/12.11.md), [16.02](book/lessons/16.02.md), [16.06](book/lessons/16.06.md).

### JoinImageWithAlpha

Собирает цвет и маску прозрачности в изображение с альфа-каналом.

**Проверьте.** В этой связке маска обозначает прозрачность, а не непрозрачность. Проверьте PNG на светлом и тёмном фоне.

Выходы: `[0] IMAGE`.

В уроках: [06.12](book/lessons/06.12.md).

### LatentCompositeMasked

Объединяет два совместимых латента с учётом маски и позиции.

**Проверьте.** После декодирования проверьте шов и фон. Одинаковая геометрия тензоров ещё не гарантирует единое латентное пространство.

Выходы: `[0] LATENT`.

В уроках: [06.18](book/lessons/06.18.md).

### LoadImageMask

Читает выбранный канал файла как MASK.

**Проверьте.** Если в PNG нет нужной альфы, явно выберите подходящий цветовой канал. Проверьте результат через MaskToImage.

Выходы: `[0] MASK`.

В уроках: [06.03](book/lessons/06.03.md), [06.04](book/lessons/06.04.md), [06.05](book/lessons/06.05.md), [06.06](book/lessons/06.06.md), [06.07](book/lessons/06.07.md), [06.08](book/lessons/06.08.md), [06.09](book/lessons/06.09.md), [06.10](book/lessons/06.10.md), [06.12](book/lessons/06.12.md), [06.13](book/lessons/06.13.md), [06.14](book/lessons/06.14.md), [06.15](book/lessons/06.15.md), [06.16](book/lessons/06.16.md), [06.17](book/lessons/06.17.md), [06.18](book/lessons/06.18.md), [07.11](book/lessons/07.11.md), [08.08](book/lessons/08.08.md), [08.10](book/lessons/08.10.md), [09.05](book/lessons/09.05.md), [10.19](book/lessons/10.19.md), [15.16](book/lessons/15.16.md), [16.04](book/lessons/16.04.md).

### MaskComposite

Сочетает две маски с выбранной операцией и смещением.

**Проверьте.** Для вычитания проверьте порядок source и destination. Визуализируйте область пересечения отдельно.

Выходы: `[0] MASK`.

В уроках: [06.16](book/lessons/06.16.md).

### MaskToImage

Превращает маску в видимое серое изображение.

**Проверьте.** Проверьте, какая часть белая и где есть промежуточные значения. Преобразование только показывает маску, не применяет её.

Выходы: `[0] IMAGE`.

В уроках: [03.09](book/lessons/03.09.md), [06.03](book/lessons/06.03.md), [06.04](book/lessons/06.04.md), [06.05](book/lessons/06.05.md), [06.06](book/lessons/06.06.md), [06.10](book/lessons/06.10.md), [06.14](book/lessons/06.14.md), [06.16](book/lessons/06.16.md), [07.11](book/lessons/07.11.md), [08.08](book/lessons/08.08.md), [08.09](book/lessons/08.09.md), [10.19](book/lessons/10.19.md), [12.01](book/lessons/12.01.md), [12.02](book/lessons/12.02.md), [16.04](book/lessons/16.04.md).

### SetLatentNoiseMask

Прикрепляет к латенту маску для последующего сэмплирования.

**Проверьте.** Само подключение не меняет готовый PNG. Декодирование способно изменить фон, поэтому для точного возврата нужна пиксельная композиция.

Выходы: `[0] LATENT`.

В уроках: [06.08](book/lessons/06.08.md), [06.15](book/lessons/06.15.md), [06.17](book/lessons/06.17.md).

### ThresholdMask

Превращает мягкую маску в двоичную по порогу.

**Проверьте.** Проверьте край в увеличении. Применённый после растушёвки порог убирает её плавные переходы.

Выходы: `[0] MASK`.

В уроках: [09.05](book/lessons/09.05.md).

### VAEEncodeForInpaint

Готовит латент из изображения с очищенной областью под маской и маской шума.

**Проверьте.** Проверьте grow_mask_by и результат до финальной вставки. Следы старого объекта и слишком большая потеря контекста — разные дефекты.

Выходы: `[0] LATENT`.

В уроках: [06.07](book/lessons/06.07.md), [06.08](book/lessons/06.08.md), [06.10](book/lessons/06.10.md), [06.11](book/lessons/06.11.md), [08.08](book/lessons/08.08.md).

<a id="group-7"></a>
## Видео, движение и контроль времени

### ConcatenateVideo

Соединяет несколько объектов VIDEO во времени.

**Проверьте.** Сверьте соседей на стыке и длительности дорожек. Если нужен единый звук, проще собрать немые планы, затем добавить общую дорожку.

Выходы: `[0] VIDEO`.

В уроках: [10.11](book/lessons/10.11.md), [10.15](book/lessons/10.15.md), [16.05](book/lessons/16.05.md).

### CreateVideo

Собирает видео из пакета кадров, частоты и необязательной звуковой дорожки.

**Проверьте.** Проверьте длительность N/FPS и отдельно начало последнего кадра (N−1)/FPS. Без SaveVideo файл не обязательно окажется в output.

Выходы: `[0] VIDEO`.

В уроках: [10.01](book/lessons/10.01.md), [10.02](book/lessons/10.02.md), [10.05](book/lessons/10.05.md), [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md), [10.10](book/lessons/10.10.md), [11.04](book/lessons/11.04.md), [11.08](book/lessons/11.08.md), [11.09](book/lessons/11.09.md), [11.10](book/lessons/11.10.md), [12.09](book/lessons/12.09.md), [16.05](book/lessons/16.05.md).

### EmptyLTXVLatentVideo

Готовит пустую временную и пространственную заготовку видео LTX.

**Проверьте.** Сверьте число кадров, шаг по времени и разрешение с конкретным VAE. Не подставляйте длину из урока о другом семействе.

Выходы: `[0] LATENT`.

В уроках: [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md).

### FrameInterpolate

Строит промежуточные изображения между соседними фазами.

**Проверьте.** Для множителя m проверьте (N−1)×m+1 кадров. Обрабатывайте планы раздельно, иначе получите гибрид на монтажной склейке.

Выходы: `[0] IMAGE`.

В уроках: [10.13](book/lessons/10.13.md).

### FrameInterpolationModelLoader

Загружает совместимую модель для синтеза промежуточных кадров.

**Проверьте.** Смена FPS сама по себе не создаёт недостающие фазы. Нужна соответствующая нода интерполяции и её веса.

Выходы: `[0] INTERP_MODEL`.

В уроках: [10.13](book/lessons/10.13.md).

### GetVideoComponents

Разбирает видео на пакет изображений, звук, частоту и сведения о цвете.

**Проверьте.** Сверьте число кадров и наличие звука. После обработки передайте в сборку исходную частоту, если задача не меняет скорость.

Выходы: `[0] images` · `IMAGE`, `[1] audio` · `AUDIO`, `[2] fps` · `FLOAT`, `[3] bit_depth` · `COMBO`, `[4] color_space` · `COMBO`.

В уроках: [10.01](book/lessons/10.01.md), [10.02](book/lessons/10.02.md), [10.03](book/lessons/10.03.md), [10.10](book/lessons/10.10.md), [10.11](book/lessons/10.11.md), [10.13](book/lessons/10.13.md), [10.14](book/lessons/10.14.md), [10.17](book/lessons/10.17.md), [10.19](book/lessons/10.19.md), [11.04](book/lessons/11.04.md), [11.09](book/lessons/11.09.md), [11.10](book/lessons/11.10.md), [14.10](book/lessons/14.10.md), [16.05](book/lessons/16.05.md).

### LoadVideo

Открывает файл как объект VIDEO со временем и, при наличии, звуком.

**Проверьте.** Для доступа к отдельным кадрам распакуйте видео. Имя файла и скриншот первого кадра не сообщают точный FPS.

Выходы: `[0] VIDEO`.

В уроках: [10.01](book/lessons/10.01.md), [10.02](book/lessons/10.02.md), [10.03](book/lessons/10.03.md), [10.10](book/lessons/10.10.md), [10.11](book/lessons/10.11.md), [10.13](book/lessons/10.13.md), [10.14](book/lessons/10.14.md), [10.15](book/lessons/10.15.md), [10.17](book/lessons/10.17.md), [10.19](book/lessons/10.19.md), [11.04](book/lessons/11.04.md), [11.09](book/lessons/11.09.md), [11.10](book/lessons/11.10.md), [14.10](book/lessons/14.10.md), [16.05](book/lessons/16.05.md).

### LTXVAddGuide

Добавляет визуальную подсказку к условиям и латенту LTX в указанной временной позиции.

**Проверьте.** Проверьте frame_idx и размер каждой опоры. Дальше должны идти обновлённые условия и латент из одного прохода.

Выходы: `[0] positive` · `CONDITIONING`, `[1] negative` · `CONDITIONING`, `[2] latent` · `LATENT`.

В уроках: [10.09](book/lessons/10.09.md).

### LTXVAudioVAEDecode

Декодирует аудиочасть LTX в звуковую волну.

**Проверьте.** Сверьте длительность и паузы относительно кадра. Подключайте совместимый аудио-VAE, а не декодер изображения.

Выходы: `[0] Audio` · `AUDIO`.

В уроках: [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md).

### LTXVConcatAVLatent

Упаковывает видеолатент и аудиолатент для совместного сэмплирования.

**Проверьте.** Это не монтаж готовых клипов. Проверьте, что оба входа относятся к одному отрезку времени.

Выходы: `[0] latent` · `LATENT`.

В уроках: [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md).

### LTXVConditioning

Передаёт частоту кадров в условия модели LTX.

**Проверьте.** Частота в условии и частота итогового контейнера — две настройки. В базовом опыте они должны совпасть.

Выходы: `[0] positive` · `CONDITIONING`, `[1] negative` · `CONDITIONING`.

В уроках: [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md).

### LTXVCropGuides

Убирает из представления LTX служебные части, добавленные визуальными подсказками.

**Проверьте.** Не заменяйте обычным обрезанием RGB-ролика. Сверьте длину после декодирования и сохранность граничных фаз.

Выходы: `[0] positive` · `CONDITIONING`, `[1] negative` · `CONDITIONING`, `[2] latent` · `LATENT`.

В уроках: [10.09](book/lessons/10.09.md).

### LTXVDualCFGGuider

Задаёт отдельные масштабы ведения видео и звука в совместной модели LTX.

**Проверьте.** Для A/B измените только один из двух CFG. Пара чисел не заменяет согласование частоты и длины.

Выходы: `[0] GUIDER`.

В уроках: [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md).

### LTXVEmptyLatentAudio

Задаёт аудиолатент LTX относительно числа кадров, частоты и совместимого аудио-VAE.

**Проверьте.** Сопоставьте frames_number и frame_rate с видеоветкой до упаковки. Это не файл тишины WAV.

Выходы: `[0] Latent` · `LATENT`.

В уроках: [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md).

### LTXVImgToVideoInplace

Добавляет кодированное опорное изображение в переданный видеолатент LTX.

**Проверьте.** Проверьте strength и bypass. Сопоставьте первый кадр с исходником после кадрирования.

Выходы: `[0] latent` · `LATENT`.

В уроках: [10.08](book/lessons/10.08.md).

### LTXVPreprocess

Подготавливает опорное изображение для LTX с заданной обработкой сжатия.

**Проверьте.** Для сравнения сохраните необработанный вход. Не меняйте одновременно силу привязки и качество подготовки.

Выходы: `[0] output_image` · `IMAGE`.

В уроках: [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md).

### LTXVSeparateAVLatent

Разделяет совместный результат LTX на видеолатент и аудиолатент.

**Проверьте.** Пройдите до обоих декодеров. Звук легко потерять, если подключён только выход изображения.

Выходы: `[0] video_latent` · `LATENT`, `[1] audio_latent` · `LATENT`.

В уроках: [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md).

### SAM3_TrackToMask

Извлекает маску из данных отслеживания SAM3.

**Проверьте.** На track_data подайте результат трекера. Сверьте object_indices и число масок. При новом запуске номера объектов могут измениться.

Выходы: `[0] masks` · `MASK`.

В уроках: [10.19](book/lessons/10.19.md).

### SAM3_VideoTrack

Рассчитывает отслеживание объектов на видео по заданному условию.

**Проверьте.** Для текстовой детекции проверьте detection_threshold. Сравните кадры до и после перекрытия: вернулся ли тот же объект?

Выходы: `[0] track_data` · `SAM3_TRACK_DATA`.

В уроках: [10.19](book/lessons/10.19.md).

### SaveVideo

Записывает объект VIDEO с заданным форматом и кодеком.

**Проверьте.** Откройте сохранённый контейнер заново, проверьте число кадров, длительность и дорожки. Превью не доказывает наличие аудио.

Выходы: `[0] video` · `VIDEO`.

В уроках: [10.01](book/lessons/10.01.md), [10.02](book/lessons/10.02.md), [10.05](book/lessons/10.05.md), [10.06](book/lessons/10.06.md), [10.08](book/lessons/10.08.md), [10.09](book/lessons/10.09.md), [10.10](book/lessons/10.10.md), [10.15](book/lessons/10.15.md), [11.04](book/lessons/11.04.md), [11.08](book/lessons/11.08.md), [11.09](book/lessons/11.09.md), [11.10](book/lessons/11.10.md), [12.09](book/lessons/12.09.md), [16.05](book/lessons/16.05.md).

### Wan22ImageToVideoLatent

Подготавливает видеолатент Wan 2.2 с заданным числом кадров и возможным стартовым изображением.

**Проверьте.** Без стартового изображения и с ним получаются разные постановки. Сверьте вариант модели, VAE и допустимые размеры.

Выходы: `[0] LATENT`.

В уроках: [10.05](book/lessons/10.05.md).

### WanSoundImageToVideo

Готовит условия и латент для совместимой модели Wan с управлением через звук и изображение.

**Проверьте.** Проверьте длину записи, признаки аудио и исходное лицо. Используйте только разрешённые записи и изображения взрослых.

Выходы: `[0] positive` · `CONDITIONING`, `[1] negative` · `CONDITIONING`, `[2] latent` · `LATENT`.

В уроках: [11.08](book/lessons/11.08.md).

<a id="group-8"></a>
## Звук и синхронизация

### AudioAdjustVolume

Меняет уровень аудиосигнала в децибелах.

**Проверьте.** Для −6 дБ ожидайте амплитуду примерно 0,501 от исходной. Это не доказательство двукратного изменения субъективной громкости.

Выходы: `[0] AUDIO`.

В уроках: [11.02](book/lessons/11.02.md), [11.10](book/lessons/11.10.md), [11.11](book/lessons/11.11.md).

### AudioConcat

Ставит одну звуковую запись до или после другой.

**Проверьте.** Проверьте direction, фактическое число каналов и сумму длительностей. На стыке ищите резкий скачок волны.

Выходы: `[0] AUDIO`.

В уроках: [11.03](book/lessons/11.03.md), [11.04](book/lessons/11.04.md), [11.06](book/lessons/11.06.md), [11.07](book/lessons/11.07.md), [11.11](book/lessons/11.11.md), [16.05](book/lessons/16.05.md).

### AudioEncoderEncode

Извлекает признаки звука из AUDIO с помощью загруженного энкодера.

**Проверьте.** К модели управления идёт AUDIO_ENCODER_OUTPUT. Для прослушивания и финальной дорожки сохраните ответвление исходного AUDIO.

Выходы: `[0] AUDIO_ENCODER_OUTPUT`.

В уроках: [11.08](book/lessons/11.08.md).

### AudioEncoderLoader

Загружает энкодер для извлечения признаков аудио.

**Проверьте.** Сверьте поддерживаемый энкодер с потребителем признаков. Это не аудио-VAE и не программа озвучки текста.

Выходы: `[0] AUDIO_ENCODER`.

В уроках: [11.08](book/lessons/11.08.md).

### AudioMerge

Сводит два сигнала в общем времени по выбранному правилу.

**Проверьте.** Для проверки используйте одинаковые длины. Усреднение ослабляет одиночный источник, сумма может перегрузить выход.

Выходы: `[0] AUDIO`.

В уроках: [11.03](book/lessons/11.03.md), [11.10](book/lessons/11.10.md), [16.05](book/lessons/16.05.md).

### EmptyAudio

Создаёт тишину заданной длительности, частоты и числа каналов.

**Проверьте.** Если нужна пауза перед ударом, проверьте, с какой стороны присоединена тишина. Согласуйте формат обеих частей.

Выходы: `[0] AUDIO`.

В уроках: [11.04](book/lessons/11.04.md), [11.06](book/lessons/11.06.md), [16.05](book/lessons/16.05.md).

### EmptyLatentAudio

Задаёт латентную заготовку для совместимой генеративной аудиомодели.

**Проверьте.** Сверьте поддерживаемую длительность. До сэмплирования и декодирования здесь нет прослушиваемой записи.

Выходы: `[0] LATENT`.

В уроках: [11.05](book/lessons/11.05.md).

### LoadAudio

Читает аудиофайл в объект AUDIO с отсчётами и частотой дискретизации.

**Проверьте.** Сверьте длительность и число каналов до изменения уровня. Отсутствие звука в браузере не всегда означает пустой файл.

Выходы: `[0] AUDIO`.

В уроках: [11.01](book/lessons/11.01.md), [11.02](book/lessons/11.02.md), [11.03](book/lessons/11.03.md), [11.04](book/lessons/11.04.md), [11.06](book/lessons/11.06.md), [11.07](book/lessons/11.07.md), [11.08](book/lessons/11.08.md), [11.09](book/lessons/11.09.md), [11.10](book/lessons/11.10.md), [11.11](book/lessons/11.11.md), [16.05](book/lessons/16.05.md).

### PreviewAudio

Позволяет прослушать волну в редакторе и передать её дальше.

**Проверьте.** Установите безопасную громкость. Для постоянного результата отдельно сохраните файл и откройте его заново.

Выходы: `[0] audio` · `AUDIO`.

В уроках: [11.01](book/lessons/11.01.md).

### SaveAudioAdvanced

Записывает переданный звук в выбранном формате.

**Проверьте.** Для численного сравнения используйте FLAC или другое сохранение без потерь. Сравнивайте отсчёты и длительность, а не размеры контейнеров.

Выходы: `[0] audio` · `AUDIO`.

В уроках: [11.01](book/lessons/11.01.md), [11.02](book/lessons/11.02.md), [11.03](book/lessons/11.03.md), [11.04](book/lessons/11.04.md), [11.05](book/lessons/11.05.md), [11.06](book/lessons/11.06.md), [11.07](book/lessons/11.07.md), [11.10](book/lessons/11.10.md), [11.11](book/lessons/11.11.md), [16.05](book/lessons/16.05.md).

### SplitAudioChannels

Разводит левый и правый каналы на два выхода.

**Проверьте.** Убедитесь, что передано стерео. Совпадающие волны могут быть просто двумя копиями моно.

Выходы: `[0] left` · `AUDIO`, `[1] right` · `AUDIO`.

В уроках: [11.11](book/lessons/11.11.md).

### TrimAudioDuration

Выбирает отрезок звуковой волны по началу и длительности в секундах.

**Проверьте.** Не задавайте конечное время вместо duration. Проверьте, остались ли начало атаки и хвост события.

Выходы: `[0] AUDIO`.

В уроках: [11.02](book/lessons/11.02.md), [11.07](book/lessons/11.07.md), [11.11](book/lessons/11.11.md).

### VAEDecodeAudio

Преобразует аудиолатент с помощью совместимого VAE в звуковую волну.

**Проверьте.** Перед записью проверьте фактическую длину и запас до перегрузки. Декодер подбирают к семейству модели.

Выходы: `[0] AUDIO`.

В уроках: [11.05](book/lessons/11.05.md).

<a id="group-9"></a>
## Геометрия, материалы и камера

### ApplyTextureToMesh

Назначает текстуры и карты материала сетке.

**Проверьте.** Проверьте развёртку на клетчатом рисунке до художественной правки. Наложение карты не исправляет плохие UV.

Выходы: `[0] mesh` · `MESH`.

В уроках: [12.07](book/lessons/12.07.md).

### CreateCameraInfo

Задаёт камеру, цель, углы, дистанцию и параметры проекции.

**Проверьте.** При сравнении двух сеток зафиксируйте одну камеру и размер изображения. Автоматическое кадрирование способно скрыть изменение масштаба.

Выходы: `[0] camera_info` · `LOAD3D_CAMERA`.

В уроках: [12.05](book/lessons/12.05.md), [12.09](book/lessons/12.09.md).

### CreateCameraOrbit

Строит последовательность положений камеры вокруг цели.

**Проверьте.** Сверьте count и углы. Убедитесь, что порядок кадров соответствует направлению поворота и финал не дублирует начало.

Выходы: `[0] camera_info` · `LOAD3D_CAMERA`.

В уроках: [12.09](book/lessons/12.09.md).

### DecimateMesh

Упрощает геометрию, уменьшая число граней.

**Проверьте.** Цель не всегда совпадает с фактическим числом треугольников. Проверьте ручку, отверстия и силуэт в нескольких видах.

Выходы: `[0] mesh` · `MESH`.

В уроках: [12.05](book/lessons/12.05.md).

### EmptyLatentHunyuan3Dv2

Создаёт исходный латент Hunyuan3D v2 для последующего сэмплирования формы.

**Проверьте.** Проверьте resolution и batch_size. Этот размер не равен количеству полигонов в сохранённой модели.

Выходы: `[0] LATENT`.

В уроках: [12.03](book/lessons/12.03.md), [12.04](book/lessons/12.04.md).

### Get3DComponents

Извлекает MESH из поддерживаемого объекта model_3d.

**Проверьте.** Проверьте, что загружена полигональная модель. Цветная картинка и набор гауссиан не равны сетке.

Выходы: `[0] mesh` · `MESH`.

В уроках: [12.05](book/lessons/12.05.md), [12.07](book/lessons/12.07.md), [12.08](book/lessons/12.08.md), [12.09](book/lessons/12.09.md).

### Hunyuan3Dv2Conditioning

Формирует положительное и отрицательное условия Hunyuan3D по визуальным признакам одного вида.

**Проверьте.** Заднюю сторону модель вынуждена предполагать. Сравните результат со скрытым контрольным видом предмета, если он есть.

Выходы: `[0] positive` · `CONDITIONING`, `[1] negative` · `CONDITIONING`.

В уроках: [12.03](book/lessons/12.03.md).

### Hunyuan3Dv2ConditioningMultiView

Размещает признаки нескольких согласованных видов в условиях многовидовой модели.

**Проверьте.** Сверьте front, left, back и right с реальной ориентацией. Отражённая картинка не является наблюдением обратной стороны.

Выходы: `[0] positive` · `CONDITIONING`, `[1] negative` · `CONDITIONING`.

В уроках: [12.04](book/lessons/12.04.md).

### Load3D

Открывает трёхмерный объект во вьюпорте, отдаёт проекции, сведения о камере и сам объект.

**Проверьте.** Дождитесь загрузки. Убедитесь, что фон, альфа и малозаметные детали совпадают с текущей камерой. Снимки из temp не заменяют исходный GLB.

Выходы: `[0] image` · `IMAGE`, `[1] mask` · `MASK`, `[2] mesh_path` · `STRING`, `[3] normal` · `IMAGE`, `[4] camera_info` · `LOAD3D_CAMERA`, `[5] recording_video` · `VIDEO`, `[6] model_3d` · `FILE_3D`, `[7] model_3d_info` · `LOAD3D_MODEL_INFO`.

В уроках: [12.01](book/lessons/12.01.md), [12.06](book/lessons/12.06.md), [12.08](book/lessons/12.08.md).

### Load3DAdvanced

Передаёт 3D-объект, сведения о модели, камеру и размеры отдельно от финального рендера.

**Проверьте.** Для получения пикселей используйте соответствующий рендерер. Сверьте ориентацию объекта и состояние камеры после повторного открытия.

Выходы: `[0] model_3d` · `FILE_3D`, `[1] model_3d_info` · `LOAD3D_MODEL_INFO`, `[2] camera_info` · `LOAD3D_CAMERA`, `[3] width` · `INT`, `[4] height` · `INT`.

В уроках: [12.05](book/lessons/12.05.md), [12.07](book/lessons/12.07.md), [12.09](book/lessons/12.09.md).

### MeshTextureToImage

Извлекает из сетки доступные карты материала в виде изображений.

**Проверьте.** Проверьте, что конкретная карта действительно есть. Различайте базовый цвет, нормали и скалярные свойства материала.

Выходы: `[0] base_color` · `IMAGE`, `[1] metallic` · `IMAGE`, `[2] roughness` · `IMAGE`, `[3] occlusion` · `IMAGE`, `[4] normal_map` · `IMAGE`.

В уроках: [12.07](book/lessons/12.07.md).

### RenderMesh

Рендерит сетку с выбранной камерой и режимом в изображение и маску.

**Проверьте.** Оцените геометрию при нейтральном материале, затем проверьте цвет. Удачный фронтальный ракурс не исключает дефектов сзади.

Выходы: `[0] image` · `IMAGE`, `[1] mask` · `MASK`.

В уроках: [12.05](book/lessons/12.05.md), [12.08](book/lessons/12.08.md), [12.09](book/lessons/12.09.md).

### RenderSplat

Получает изображение и маску из набора пространственных гауссиан.

**Проверьте.** Сравните фон, положение камеры и силуэт. Ореол или разрежённые края исследуйте на нескольких ракурсах.

Выходы: `[0] image` · `IMAGE`, `[1] mask` · `MASK`.

В уроках: [12.11](book/lessons/12.11.md).

### SaveGLB

Сохраняет геометрию или поддерживаемый файловый 3D-объект.

**Проверьте.** Сверьте фактическое расширение и содержимое: файловый вход для splat не становится полигональным GLB из-за имени ноды.

Нет выходных портов для следующей ноды.

В уроках: [12.03](book/lessons/12.03.md), [12.04](book/lessons/12.04.md), [12.05](book/lessons/12.05.md), [12.07](book/lessons/12.07.md), [12.11](book/lessons/12.11.md).

### SplatToFile3D

Упаковывает набор гауссиан в выбранный файловый формат для следующей ноды.

**Проверьте.** Проверьте поддержку формата в целевом просмотрщике и отдельно сохраните файл. Эта упаковка не строит сетку.

Выходы: `[0] model_3d` · `FILE_3D_SPLAT_ANY`.

В уроках: [12.11](book/lessons/12.11.md).

### TripoSplatConditioning

Собирает два условия и латент для TripoSplat из подготовленного вида и совместимых энкодеров.

**Проверьте.** Проверьте компоненты кодирования отдельно от декодера гауссиан. Все три выхода участвуют в дальнейшей цепочке.

Выходы: `[0] positive` · `CONDITIONING`, `[1] negative` · `CONDITIONING`, `[2] latent` · `LATENT`.

В уроках: [12.11](book/lessons/12.11.md).

### TripoSplatPreprocessImage

Готовит центрированный квадрат с объектом, отступами и чёрным фоном для TripoSplat.

**Проверьте.** Маска должна выделять предмет. Проверьте края ручки после инверсии альфы и эрозии.

Выходы: `[0] image` · `IMAGE`.

В уроках: [12.11](book/lessons/12.11.md).

### VAEDecodeHunyuan3D

Декодирует итоговое представление формы в объёмное поле VOXEL.

**Проверьте.** Отделите качество поля от настроек извлечения поверхности. Проверьте память перед увеличением разрешения.

Выходы: `[0] VOXEL`.

В уроках: [12.03](book/lessons/12.03.md), [12.04](book/lessons/12.04.md).

### VAEDecodeTripoSplat

Декодирует латент в представление сцены из гауссиан SPLAT.

**Проверьте.** Зафиксируйте отдельный seed этой ноды и число гауссиан. Не оценивайте результат числом треугольников.

Выходы: `[0] splat` · `SPLAT`.

В уроках: [12.11](book/lessons/12.11.md).

### VoxelToMesh

Извлекает поверхность из объёмного поля по порогу и алгоритму.

**Проверьте.** При одинаковом поле сравните два порога. Проверьте перемычки между деталями и исчезновение тонких частей.

Выходы: `[0] MESH`.

В уроках: [12.03](book/lessons/12.03.md), [12.04](book/lessons/12.04.md).

<a id="group-10"></a>
## Строки, локальная модель и данные

### LLMSessionChatNode

Внешняя нода для диалога с локальной моделью в сессии, в том числе с GGUF.

**Проверьте.** Дайте учебному диалогу отдельный ID, проверьте память и библиотеку. Нужен вывод assistant_text, не вся история.

Выходы: `[0] assistant_text` · `STRING`.

Пакет: `comfyui-llm-session`. Сверьте его версию и происхождение до запуска.

В уроках: [13.03](book/lessons/13.03.md).

### PrimitiveStringMultiline

Хранит многострочный текст как отдельный источник для других нод.

**Проверьте.** Сделайте общую часть промпта одной строкой графа и передайте обеим веткам. Перед генерацией выведите собранную строку.

Выходы: `[0] STRING`.

В уроках: [13.01](book/lessons/13.01.md), [13.04](book/lessons/13.04.md), [13.05](book/lessons/13.05.md), [13.07](book/lessons/13.07.md), [13.09](book/lessons/13.09.md), [13.10](book/lessons/13.10.md), [14.11](book/lessons/14.11.md), [16.08](book/lessons/16.08.md).

### RegexExtract

Извлекает совпадение или группу из текста по регулярному выражению.

**Проверьте.** Проверьте отсутствующее, пустое и повторное поле. Пустой результат может указывать и на неверное выражение.

Выходы: `[0] STRING`.

В уроках: [13.07](book/lessons/13.07.md).

### StringCompare

Сравнивает строки по выбранному правилу и возвращает BOOLEAN.

**Проверьте.** До переключателя проверьте режим и регистр. Пустая строка и один пробел без очистки могут дать разные ветки.

Выходы: `[0] BOOLEAN`.

В уроках: [13.07](book/lessons/13.07.md), [13.10](book/lessons/13.10.md).

### StringConcatenate

Соединяет две строки в указанном порядке через delimiter.

**Проверьте.** Посмотрите готовый текст. Проверяйте пробелы, разделитель и пустую вторую часть, прежде чем менять модель.

Выходы: `[0] STRING`.

В уроках: [13.01](book/lessons/13.01.md), [16.08](book/lessons/16.08.md).

### StringTrim

Снимает пробельные символы с выбранных краёв строки.

**Проверьте.** Проверьте ответ из одних пробелов. Внутренние переводы строк и повторные ключи эта операция не исправляет.

Выходы: `[0] STRING`.

В уроках: [13.07](book/lessons/13.07.md).

### TextGenerateV2

Получает текст через поддерживаемую генеративную модель. У неё разные выходы для итогового текста и рассуждений.

**Проверьте.** В ветку изображения передавайте проверенный generated_text. Сначала покажите его отдельно, не подключайте автоматически thinking.

Выходы: `[0] generated_text` · `STRING`, `[1] thinking` · `STRING`.

В уроках: [13.02](book/lessons/13.02.md), [13.06](book/lessons/13.06.md), [16.08](book/lessons/16.08.md).

<a id="group-11"></a>
## Управление графом и собственные ноды

### ComfyMathExpression

Вычисляет выражение над входными величинами и отдаёт результаты разных числовых типов.

**Проверьте.** Для ширины и высоты нужен INT. Проверьте округление на нечётном размере и порядок подстановки переменных.

Выходы: `[0] FLOAT`, `[1] INT`, `[2] BOOL` · `BOOLEAN`.

В уроках: [15.01](book/lessons/15.01.md), [15.02](book/lessons/15.02.md), [15.03](book/lessons/15.03.md), [15.05](book/lessons/15.05.md), [15.06](book/lessons/15.06.md), [15.07](book/lessons/15.07.md).

### ComfySwitchNode

Выбирает один из двух входов по логическому условию. Поддерживает отложенный запрос нужной ветки.

**Проверьте.** Отдельный выход сохранения может заставить посчитаться и другую ветку. Сверьте историю, события и кэш, а не только картинку.

Выходы: `[0] output` · `*`.

В уроках: [13.04](book/lessons/13.04.md), [13.07](book/lessons/13.07.md), [15.04](book/lessons/15.04.md), [15.07](book/lessons/15.07.md).

### EndLoop

Завершает цикл, отделяет возвращаемое значение от состояния для следующей итерации.

**Проверьте.** Сравните accumulate в двух режимах. Список выходов не равен одному тензору изображений в пакете.

Выходы: `[0] outputs` · `*`.

В уроках: [15.06](book/lessons/15.06.md).

### NPDimensions

Учебная V3-нода. Читает ширину, высоту и размер пакета из тензора IMAGE и собирает подпись.

**Проверьте.** Проверьте горизонтальную картинку и пакет из трёх кадров. Код в tools/extension, запуск только в отдельной среде.

Выходы: `[0] подпись` · `STRING`.

Пакет: `nightpost_lab`. Сверьте его версию и происхождение до запуска.

В уроках: [15.15](book/lessons/15.15.md), [15.18](book/lessons/15.18.md).

### NPFileLabel

Учебная V3-нода. Добавляет к строке префикс из соседнего label.txt и учитывает содержимое файла в ключе кэша.

**Проверьте.** Измените подпись при той же длине. Поместите тестовую копию отдельно от рабочего ComfyUI и убедитесь, что пересчиталась нужная ветка.

Выходы: `[0] STRING`.

Пакет: `nightpost_lab`. Сверьте его версию и происхождение до запуска.

В уроках: [15.17](book/lessons/15.17.md).

### NPMaskedInvert

Учебная V3-нода. Инвертирует цвет в пределах MASK с учётом силы, не меняя исходный тензор.

**Проверьте.** Проверьте одинарную маску на пакете, силу 0 и отклонение маски другой высоты. Сравните пиксели вне белой части.

Выходы: `[0] IMAGE`.

Пакет: `nightpost_lab`. Сверьте его версию и происхождение до запуска.

В уроках: [15.16](book/lessons/15.16.md).

### PrimitiveBoolean

Подаёт логическое значение в условную ветку.

**Проверьте.** Прежде чем запускать тяжёлую схему, проверьте True и False на двух легко различимых изображениях.

Выходы: `[0] BOOLEAN`.

В уроках: [15.07](book/lessons/15.07.md).

### PrimitiveInt

Задаёт одно целое число, которое можно раздать нескольким входам.

**Проверьте.** Проверьте режим изменения значения после Run. Для парного сравнения обеим веткам нужен один и тот же seed.

Выходы: `[0] INT`.

В уроках: [01.08](book/lessons/01.08.md), [01.13](book/lessons/01.13.md), [02.09](book/lessons/02.09.md), [09.02](book/lessons/09.02.md), [13.11](book/lessons/13.11.md), [15.01](book/lessons/15.01.md), [15.02](book/lessons/15.02.md), [15.03](book/lessons/15.03.md), [15.05](book/lessons/15.05.md), [15.07](book/lessons/15.07.md), [16.09](book/lessons/16.09.md).

### StartLoop

Задаёт ограниченный цикл и передаёт номер итерации и состояние.

**Проверьте.** Начните с трёх шагов. В простом режиме индексы начинаются с нуля, поэтому при трёх проходах последний индекс равен двум.

Выходы: `[0] iteration_index` · `INT`, `[1] is_first` · `BOOLEAN`, `[2] is_last` · `BOOLEAN`, `[3] list_item` · `*`, `[4] current_iteration_value` · `*`.

В уроках: [15.06](book/lessons/15.06.md).
