# Using NYX

![NYX out of the box](screenshot-glass.jpg)

Everything works with the normal LG remote (arrows, OK, Back) and with the
Magic Remote pointer (hover, click, click and hold, scroll wheel). Lists and
menus wrap around: Up on the first entry jumps to the last one and back.

The features that are modules have their own pages: [Picture Frame](modules/picture-frame.md),
[Plex](modules/plex.md), [Philips Hue](modules/hue.md),
[Remote Buttons](modules/remote-buttons.md), [AV receiver button](modules/av-receiver.md),
[privacy lock and App Store](modules/privacy-lock.md).

## Home screen

- App cards start in the order LG had them. Your changes are saved on the
  TV (`/var/lib/webosbrew/atvhome/config.json`) and survive updates.
- **Back** jumps to the first row. **Home** always brings you back here.
- **Hold OK** on an app or folder (about half a second) opens
  [Organize Apps](#organize-apps), with the focus where it was.

- **Up** from the first row reaches the buttons at the top left:

| Button | What it does |
|---|---|
| **Settings** (gear) | Language, Look, Features (and App Store with the privacy lock) |
| **Light** (bulb) | With [Home Assistant lights](modules/home-assistant.md): one press the Movie scene, the next Relaxed (glows while Movie is on). With [Philips Hue](modules/hue.md): cinema scene on / back; hold OK: rooms and lights |
| **AV Receiver** (speaker) | With the [AV receiver button](modules/av-receiver.md): sound to the receiver on HDMI eARC |

Logos on the cards are sharp because NYX cuts them out of the apps'
splash screens by itself: [Sharp logos](LOGOS.md).

## Settings

Settings is a full page in two columns: its rows on the left, and on the
right what the selected row holds. **OK** or **Right** opens it; then the list
you came from stays on the left (the way back, its row lit), the menu fills
the right, and **Left** or **Back** goes back. The title shows the way there
(Settings › Features › Picture Frame). The design is inspired by
the Luma launcher's settings (slim pills with a hairline edge, a light pill
for the selection); our own touches are the ring
in the focus bar's colour around the selection and the matching glow in the
corner, the wallpaper showing through the dark glass, the small line icons
and the key hints at the bottom. Menus over the picture grids and the home
screen (picture options, sort, confirmations) are panels and sheets in the
same style.

| Row | What it holds |
|---|---|
| **Language** | English or German |
| **Look** | How the home screen looks (below) |
| **Features** | Every module installed on this TV (below) |
| **App Store** | Only with the [privacy lock](modules/privacy-lock.md): opens LG's store, locks again when you leave it |

<img src="images/settings.jpg" alt="Settings: the rows on the left, a preview of the selected one on the right" width="720">

<img src="media/settings.webp" alt="Settings in motion: the preview follows the selection; Look shows the home screen live" width="720">

<img src="images/help.jpg" alt="Settings, Help" width="720">

**Look.** Rows with arrows change with Left/Right:

| Setting | What it does |
|---|---|
| **Wallpaper** | The picture behind the home screen ([Pictures](#pictures)) |
| **Rotate Wallpaper** | **Off** (default) or **On**: a new wallpaper at a set interval, from Favourites when it holds two or more pictures, otherwise from all pictures. It changes while the home screen is on, or when it comes back after an app; never while a menu is open. Choosing a wallpaper by hand starts the interval again |
| **Change every** | With Rotate Wallpaper on: **5**, **15** (default), **30** or **60** minutes |
| **App cards** | **Glass** (default): dark glass cards like the top-left buttons, the logo on it in the brand's colour (white logos take the brand colour, lightened to read well; logos with their own colours keep them). **Colour**: each card in the app's brand colour |
| **Row spacing** | **Compact**, **Even** (default, the same as between the columns), **Roomy**, **Wide** |
| **Selected app** | What marks the focused app: **Bar** (default), a slim bar under it; **Name**; **Nothing** |
| **Bar colour** / **Bar brightness** | With Bar: white, blue, green, yellow, orange, red, pink or purple; 20 to 100 % |
| **Clock** | The clock at the top right |

**Features.** One row per installed module with On / Off. Each opens its own
menu: the **On / Off** switch on top, a line about what it does, and its
settings below, greyed out while it is off. Off hides the feature everywhere
and stops what it runs on the TV (Remote Buttons gives the buttons back to
LG, the Picture Frame no longer replaces the screensaver); its settings stay.
To take a module off the TV completely, run `install.sh` again and untick it
([Installing](INSTALL.md#changing-it-later)).

**Help.** Screens that do something a normal TV doesn't have a small **i**
next to the title (**Up** from the top row reaches it). It shows a small
legend in a corner: the remote keys drawn as key caps and a few words. It
doesn't block anything; **i** again or leaving the screen closes it. The home
screen's keys are in Settings' **i**.

<img src="images/look.jpg" alt="Settings, Look" width="720">

<img src="images/features.jpg" alt="Settings, Features" width="720">

## Organize Apps

**Hold OK** on any app or folder. Every tile gets a dashed outline; **OK
opens a tile's options**, **hold OK** picks it up to move it (arrows, OK drops
it), **Back** is done:

<img src="images/organize.jpg" alt="Organize Apps: edit mode" width="720">

<img src="media/organize.webp" alt="Hold OK: Organize Apps; hold OK again to move a card" width="720">

<img src="images/app-options.jpg" alt="OK on an app in Organize Apps: Move, Add to Folder, Remove from Home Screen" width="720">

| On an app | On a folder |
|---|---|
| Move, Add to Folder, Remove from Home Screen, **Logo** (Left/Right: the sharp logo NYX cuts from the app's splash screen, or the app's own icon, e.g. Apple TV's colourful one), Uninstall | Open, Move, Rename, Choose Apps, Remove Folder |

The cards at the end of the grid:

- **Add Apps**: every installed app as a card, including the ones LG hid.
  A check mark means it is on the home screen, dimmed means it is not.
  OK switches it, Back is done.
- **New Folder**: give it a name, then tick its apps the same way.
- **Uninstall Apps**: OK marks apps (red bin), Back asks once for all of
  them. Homebrew Channel and the NYX apps are never offered, because
  removing Homebrew would lose root.
- **Reset Layout**: folders, order and the app selection go back to LG's.

**Move** works with the arrows; OK drops the tile. **Back** leaves edit mode,
every change is already saved.

## Pictures

Settings, **Look**, **Wallpaper** and the Picture Frame's **Pictures** open the
same picture library: the same folders, the same crops, the same screens.

<img src="images/pictures.jpg" alt="The picture library" width="720">

- **Folders** as cards with a mosaic of their pictures: **All pictures**, your
  folders, **New Folder**, **From USB** (and **None** for the wallpaper).
  **Favourites** (right after All pictures) is built in: it holds the
  pictures marked ★, can be the frame's pictures, and can't be renamed or
  deleted.
  **OK** opens a folder. **Hold OK** on a folder: **View in Gallery** (from
  its first picture), **Choose Pictures** (OK puts a picture in or takes it
  out), **Rename**, **Delete Folder** (asks first, with **Cancel** selected;
  the pictures stay). On All pictures it offers View in Gallery. A picture
  can be in several folders.
- **Inside a folder**, OK does what the menu is for: from Wallpaper it sets
  the picture as the wallpaper (check mark), from Picture Frame it starts the
  frame with that folder, beginning at that picture.

  <img src="images/all-pictures.jpg" alt="All pictures with the sort button" width="720">

- **⇅ in every folder** (Up from the top row, left of the i): sort by
  **Name** (A–Z), **Uploaded** (when it came to the TV, newest first) or
  **Date taken** (from the photo's EXIF or a date in its file name, newest
  first; pictures without one go last). From Phone reads the date on the
  phone before it scales the picture, so it isn't lost. One order for all
  folders (the frame shuffles anyway).
  Under **Filter**, **Duplicates only** shows just the pictures that look
  like another one in the folder (the same test as From Phone, below), each
  group side by side, so you can delete the extra copy (hold OK).
- **Titles**: a picture named only by a number (Android's picker sends most
  photos as `1000094801`) shows the date it was taken instead, when known.

  <img src="images/sort-menu.jpg" alt="Sort and filter menu" width="350"> <img src="images/duplicates.jpg" alt="Duplicates only" width="350">

- **Hold OK on a picture**: **Favourite** (☆/★), **View in Gallery**, **Made by** (who made it: a name used before, a new one, or nobody; shown in the gallery and under the selected picture), **Crop**, which **folders** it is in, and
  **Delete Picture** (asks first, with **Cancel** selected, so a quick OK
  after the hold can't delete; removes it from the TV and all folders; not
  offered for the pictures that come with the app).

  <img src="images/picture-options.jpg" alt="Hold OK on a picture" width="720">

- **Gallery card** on the home screen (moves, goes into folders and off the
  home screen like any app): the picture library, where OK on a folder (All
  pictures, Favourites, yours) shows it in the gallery straight away and OK on
  a picture opens the gallery there.
- **View in Gallery**: the picture fullscreen with the pictures of the grid
  you came from (same order) as a row of previews at the bottom. **Left** /
  **Right** go through them, **CH+** makes the picture a favourite (or no longer one), **Down** slides the row out of sight and **Up**
  brings it back (OK toggles it too), **hold OK** opens
  the picture's options (crop, delete, favourite …), **Back** closes. The keys
  show at the top for a moment when it opens. The preview shows at once; the
  sharp picture follows when you rest on one. It is a copy at the screen's own
  size (3840×2160), which NYX makes once per picture in the background
  while the home screen sits still (a few seconds each); until a picture has
  one, the whole picture is used.

  <img src="images/gallery.jpg" alt="Gallery" width="720">

  <img src="media/gallery.webp" alt="The Gallery card: a folder straight into the gallery" width="720">

- **Crop**: a 16:9 frame over the whole picture. It opens in the bar:
  smaller, larger, how sharp it is (**4K**, or how much it gets enlarged),
  **Reset**. **Up** moves to the frame: the arrows move it (or drag it with
  the Magic Remote, the wheel resizes), **OK** saves and goes back to the bar,
  **Back** goes back without saving. **↻** turns the picture a quarter to
  the right (for a sideways photo; a picture stored on the TV is saved turned
  a moment after the last press, its crop starts over). **✂** (pictures stored on the TV) cuts
  the file to the frame for good, after a confirmation, to save space when
  only the crop is worth keeping; it can't be undone. The crop is remembered, never cut into the file, and
  used everywhere: the home screen shows it, the picture frame rests on it
  (Still) or glides towards it (Pan).

  <img src="images/crop.jpg" alt="Crop screen" width="720">

  <img src="media/crop.webp" alt="Moving the crop frame" width="720">

- **From Phone** shows a QR code. Scan it with the phone's camera (phone and
  TV in the same network) and choose pictures on the phone. The phone's page
  shows them under **New**. A picture that looks like one already on the TV
  shows that TV picture beside it and starts left out, so you can see
  whether it is the same; tap a picture to add it or leave it out, then
  **Add … to the TV**. A line above that button counts the pictures left out
  this way ("3 left out (already on the TV)") with **Add anyway** for all of
  them. "Looks like" = the same name (ignoring the -12345 imports add), the
  same fingerprint (a 64-bit sketch of the picture; the phone makes it, the TV
  makes its own once, in the background, the first time the picture library
  opens) or taken at the same second (not a date without a time, which a
  name like `IMG-20230222-WA0001` gives a whole day of pictures, and not two
  pictures whose fingerprints differ: burst shots share the second). Android's
  picker sends most photos with a number as their name, so names alone miss
  them. They go straight into All Pictures, uncropped (crop them later, hold
  OK on a picture), and show up next to the code. The phone sends them
  already turned upright and scaled to about 18 megapixels, as JPEG: anything the phone can show (JPG, PNG, HEIC, WebP …) works; RAW files (DNG, CR2, NEF …) don't, save them as JPEG first. The phone's
  page only opens with the code's random address, and only for the first phone
  that opens it (anyone scanning the code after that is refused). The TV listens
  while the From Phone screen (the QR code) is open: **Back** on it closes the
  connection. The screensaver or the Picture Frame taking over doesn't: while
  the phone is sending, it stays open (until 10 minutes after the phone's last
  request), and opening From Phone again continues the same session. 30
  minutes without the phone close it in any case (the screen then says so). Refused when less than 150 MB would be left on the TV.

  <img src="images/from-phone.jpg" alt="From Phone (QR code and address blurred here)" width="720">

- **From USB** shows the pictures (JPG, PNG) on a USB stick. OK opens the crop
  screen; **OK** in the frame adds the whole picture (scaled down to about 18 megapixels
  when it is bigger) with its crop and a preview. From Wallpaper it also
  becomes the wallpaper. Refused when less than 150 MB would be left on the TV.

**Museum prints** (installer checklist, or copy `prints/` from the repo): 16
public-domain paintings by Monet, Turner, Henri-Edmond Cross and Twachtman,
uncropped, up to 16 megapixels, with previews. Ten have enough detail for a
sharp 4K frame across their width; the smaller six get enlarged slightly when
they fill the screen. Credits: `prints/CREDITS.md`.

Wallpapers can also be copied straight to `/media/developer/atvhome-pictures/`
on the TV (3840x2160 looks best: the TV draws the home screen at 4K).
