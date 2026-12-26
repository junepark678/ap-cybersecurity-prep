# The Trainer

The Trainer asks questions on the skills that need work, one after another or in
short sets, and has one-page sheets to read. Every answer is explained.

You have two files:

- the **AppImage**, for your Linux computer. It holds the mock exams and the
  Trainer.
- the **APK**, for your Android phone. It holds the Trainer only.

Each works on its own, without a network. If you want the same progress on
both, a separate app called Syncthing copies a folder between them.

The Trainer does not predict a score.

1. [Install on your computer](#install-on-your-computer)
2. [Install on your phone](#install-on-your-phone)
3. [Answer your first questions](#answer-your-first-questions)
4. [Share progress between the two](#share-progress-between-the-two)
5. [Update](#update)
6. [Add your own questions](#add-your-own-questions)
7. [How strength and review dates work](#how-strength-and-review-dates-work)
8. [When something looks wrong](#when-something-looks-wrong)
9. [What is stored, and how to remove it](#what-is-stored-and-how-to-remove-it)

## Install on your computer

You need a 64-bit Intel or AMD computer running Linux with a normal desktop.

1. Move the AppImage file to a folder where you want to keep it.
2. Open the file's properties and allow it to run as a program. In a terminal,
   `chmod +x` and the file's name does the same.
3. Open it. You see a window headed **Practice Exam**.
4. Press **Open the Trainer**. You see the Trainer's first page.

**Home**, at the left, takes you back to the mock exams. The app opens where you
were last: in the Trainer, or at the mock exams.

If nothing happens, start the file from a terminal to see why. If it says
something about FUSE, install your distribution's `fuse3` package, or start it
with `--appimage-extract-and-run` after the file's name.

## Install on your phone

You need Android 8 or newer. You do not need Google services or an app store.

1. Copy the APK file to the phone, for example into `Download` with a USB
   cable. The file for a phone ends in `-arm64.apk`.
2. Open the file on the phone, in the files app.
3. Android may say that this app may not install unknown apps. Then follow the
   button to its settings, allow it and go back. It may also warn you about
   unknown apps: press **Continue**.
4. Press **Install**.
5. Open **Trainer**. You see the first page.

## Answer your first questions

The first page asks which programs you are preparing for. Every program is on.
Turn off the ones you do not need. You may add an exam date: in the three weeks
up to it, that program counts double when questions are shared out.

If you already use the Trainer on your other device, do not answer yet. Go to
[Share progress between the two](#share-progress-between-the-two) first.

1. Press **Start** on the phone, or **Start 5 minutes** on the computer. You see
   a question.
2. Choose or type an answer and press **Check**. You see whether it is right,
   and why. If you have no idea, press **I don’t know**.
3. Go on with the button that now stands where **Check** was.

There are two ways to go on, and the switch **Next up** at the top of **Start**
chooses between them.

**On**, as it is on the phone: open the app, and the next question is there. The
button after an answer names the one that comes, such as **Next up: Boundaries**,
and why it comes. There is no length to choose and nothing to finish. Stop when
you like, in the middle of a question too: it is there when you come back, with
what you entered. Looking at a question without touching it counts for nothing.

When you miss the first question on a new skill, or miss a skill twice in a row,
something short to read comes first: its key idea or an example. It asks nothing
and is not recorded, and the next question is on that skill. **Skip** goes
straight to another question. A skill has one such piece in a sitting. Under each
explanation a line counts today's questions and how many you had right.

**Off**, as it is on the computer: **Start** offers a set of 2 to 20 minutes.
**Next** brings its next question. After the last one, press **Finish**. You see
how the set went and which questions to look at again, and can begin another.
**Leave** stops a set in the middle. Every checked answer is already saved. For
12 hours, **Continue** on **Start** takes you back.

You can move the switch at any time, also in the middle of a question. From a
set, press **Leave** first: your place in it is kept. The switch holds for the
device you are on, not for your other one. A focus session, placement and
a set that you begin under **Skills** end with their summary either way.

The other pages:

- **Skills**: every skill with its strength and when it is due. **Choose
  skills** opens the grid described below.
- **Sheets**: the key idea, a worked example and common traps of a skill. Some
  hold more: open **More worked examples** below the quick checks. A focus
  session reads a sheet and then asks questions, for 15 to 45 minutes.
- **Progress**: whether you get better, what is still weak, how long a question
  takes and which mistakes you made more than once. See
  [What the numbers mean](#what-the-numbers-mean).
- **Settings** (the gear on the phone): programs and exam dates, placement,
  sync, question packs, the licences of what the app contains, and its version.

**Placement**, on the first page or in **Settings**, asks a few questions from
every unit to see where to begin. It has no time limit.

### Choose what to practise

Without a choice, the Trainer picks from all the skills of your programs. To
practise only some of them:

1. Press the line that says what is asked, such as **All skills**: over the
   question, or on **Start** above the button. **Choose skills** under **Skills**
   opens the same page. Every skill is a tile with its strength: **Shaky**,
   **Building**, **Solid** or **New**.
2. Tap the tiles you want. **All** beside a unit or a program takes all of it.
   **Find a skill** searches the names of skills and units. The buttons below it
   show one program at a time, and a number on one says how many of its skills
   you have chosen. Neither changes your choice.
3. Press **Practise 3 skills**, or Enter on a tile if you use a keyboard. The
   number is that of your choice.

With several skills, the questions change between them and leave none out. The
same skill comes three times in a row only when the others have no question left.

Your choice stays when you leave the page or close the app. With **Next up** on,
the next question follows it at once; one that you have begun to answer stays
until it is answered. Your other device has the choice once you have answered a
question of it. **All skills** ends it.

## Share progress between the two

Skip this if you use one device only.

Syncthing is a free app that keeps a folder the same on two devices. The
Trainer writes its progress into that folder, and Syncthing copies it. Set up
Syncthing first, then point the Trainer at the folder.

### Install Syncthing on both

- **Computer:** install the `syncthing` package of your distribution and start
  it. Its page opens in your browser, at `http://127.0.0.1:8384`. To start it
  at every login, most distributions accept
  `systemctl --user enable --now syncthing`.
- **Phone:** install **Syncthing-Fork** (from F-Droid, or from the releases
  page of its project) or **BasicSync** (from its releases page). The older app
  named only “Syncthing” is no longer maintained. Open the one you installed and
  allow what it asks for: access to all files, notifications, running in the
  background and, from Android 17, the local network. It does not need your
  location. BasicSync asks for access to files only once it has a folder.

The words on Syncthing's buttons differ a little between these.

### Connect the two Syncthings

Each of the two has to be added in the other. Until then no folder can be shared.

1. On the computer's Syncthing page, open **Actions** and **Show ID**. You see
   a long code and a square QR code.
2. In the phone app, add a device and scan that code. Save it. In BasicSync,
   press **Open web UI** first, then **Add Remote Device** and the camera.
3. After a moment the computer's page says that a new device wants to connect.
   Accept it and save.

Both devices need to be on the same network, or both online.

### Make and share the folder

1. On the computer, make the folder `Documents/apcy-sync`.
2. On the computer's Syncthing page, **Add Folder**. Type `apcy-sync` as its
   label and give it that folder as its path. Under **Sharing**, tick the
   phone. Under **Advanced**, the folder type is **Send & Receive**. Save.
3. On the phone, pull down the notifications. Syncthing-Fork says there that the
   computer wants to share a folder. Its **Folders** page does not show the
   offer. Press **Accept**. BasicSync shows the offer on its web page.
4. For **Directory**, choose `Documents/apcy-sync` on the phone, making the
   folder if it is not there. The type is **Send & Receive** here too. If the
   app says that the folder label must not be empty, type `apcy-sync` there.
   Save.
5. In BasicSync, go back to its first page and press **Allow local storage
   access**. Until then it copies nothing.

### Keep Syncthing running on the phone

1. In the settings of Syncthing-Fork, under **Behaviour**, turn on
   **Autostart**. Without it, nothing is copied after the phone restarts until
   you open the app once.
2. In Android's settings for the Syncthing app, set its battery use to
   **Unrestricted**. The words differ between phones. Without this, Android may
   stop it and nothing arrives.

### Point the Trainer at the folder

On the computer:

1. Open the Trainer, then **Settings** and **Sync**.
2. Press **Choose folder**. A window named **Choose the sync folder** opens.
3. Open `Documents`, select `apcy-sync` and press **Choose**.
4. You see **Up to date.** Under **Devices** is this computer.

On the phone:

1. If the phone has never been used, press **I already use Trainer on another
   device** on the first page. Otherwise open **Settings** and **Sync**.
2. Press **Choose folder**. Android's folder chooser opens.
3. Open `Documents`, then `apcy-sync`. Press Android's **Use this folder** and
   **Allow**.
4. If progress from the computer has arrived, the Trainer asks **Use this
   folder?** and lists it. Press its **Use this folder**.
5. On a phone that had not been used, the Trainer now goes back to **Start** by
   itself, and a line there says whose progress the phone now has. Otherwise you
   see **Up to date.** If Syncthing has not copied anything yet, **Start** says
   **Nothing has arrived yet**: wait, and it shows up by itself.

Your computer's name appears under **Devices** on the phone, and the phone's on
the computer. **Rename** changes the name of the device you are on.

**Check it:** answer a question on the phone. With Syncthing running on both
and both Trainers open, the computer's **Sync** page shows the phone's last
answer within a few minutes.

The files in the folder are plain text. Anyone who can open the folder can read
your answers. The Trainer itself sends nothing, and it cannot tell whether
Syncthing is running: **Up to date** means that the folder has everything, not
that the other device has.

Mock exams and their answers stay on the computer.

## Update

You keep your progress: it is stored apart from the two files.

**Computer:** close the app. Put the new AppImage where the old one was, allow
it to run, and open it. Delete the old file.

**Phone:** open the new APK and press **Update**. Android may warn you about
unknown apps first: press **Continue**. Delete the old APK.

**Never uninstall the app to get an update.** Uninstalling deletes the progress
on the phone. If Android says the app was not installed, stop, and ask the
person who gave you the file.

The end of **Settings** shows the **Version**. It is the same on both devices
when their files were made together, and another one after an update.

Update both devices. Until you do, the older one may say that another device
uses a newer Trainer.

An update may bring a program. **Calculus BC** is one: it arrives switched on,
and **Start** says so until you have answered one of its questions. It comes
more often at first, so that it catches up with the others: up to two questions
in three come from it. If you are not preparing for it, press **Turn it off**
there. **Settings** switches it on again.

## Add your own questions

A *pack* is one file of questions that you write. It needs the sync folder.

1. Copy the shortest example from [Writing a question pack](trainer-packs.md)
   into a plain text file.
2. Name it with 1 to 24 small letters and digits, ending in `.json`, for example
   `tonight.json`. Inside, `id` must be the same word, and each question's id
   looks like `x-tonight-001`.
3. Change the words to your own. Keep to plain characters: no curly quotes.
   `skill` says which skill a question is for; the ids are in
   [skills.json](../trainer/skills.json). <!-- trainer-prefixes:start -->In this release they start with `cy-`, `bc-`, `sat-rw-` or `sat-m-`.<!-- trainer-prefixes:end -->
4. In the sync folder, make a folder named `packs` and put the file there.
5. Open **Settings** and **Question packs**. Under **Loaded** you see the file
   and how many questions it has. Under **Not loaded** you see why not. It can
   take a minute. A file that is not whole, or that lacks a comma, quote or
   bracket, is under **Still arriving** for ten minutes.

Questions from a pack are marked **Extra question**. To remove them, delete the
file.

## How strength and review dates work

Each skill's strength is your recent share of right answers on it.

- A hard question answered right counts more, and so does an easy one answered
  wrong.
- With each new answer, the older ones count 0.8 times as much as before.
- A skill starts from how you do in its whole unit.

A skill is **New** until it has 3 answers. Then it is **Shaky** below one half,
**Building** below three quarters, and **Solid** from there.

Reviews follow a ladder of waits: 0, 1, 3, 7, 14, 30 and 60 days.

- A right answer moves one step up, once at least 90% of the current wait has
  passed. An early right answer moves nothing.
- A wrong answer, or **I don’t know**, moves two steps down.

Answers you bring in from a mock exam count half.

## What the numbers mean

**Progress** looks at the last 8 weeks. **Now** is the last 4 weeks and
**Before** is the 4 weeks before them. If you started later, each is half of
the time so far. The buttons at the top choose one program or all. It counts the
answers of all your devices, but not answers from a mock exam, withdrawn
questions or what you have reset.

- **Better or not.** The Trainer asks harder questions as you get better and
  brings back what you missed, so your share of right answers hardly moves. The
  page therefore sets like against like: easy questions against easy ones, and a
  skill against itself where it has five answers in both periods. Only
  questions that were new to you count. It says that you get more or fewer right
  only when chance alone would seldom give such a difference. **No clear change
  from before** can still hide a small one.
- **Too few answers to tell yet** is the usual answer in the first weeks. At 5
  minutes a day it can take 8 weeks before even a clear change shows. At 20
  minutes a day it takes about 4 to 8 weeks. After some months with one program,
  most questions at your level are ones you have seen before. The page then says
  that there is little new to compare.
- **Still weak**: up to four **Shaky** or **Building** skills, the weakest
  first. **Practise these** starts a set on them.
- **Time for a question**: half of your answers were faster and half slower.
  **I don’t know** and questions left open for 5 minutes or more do not count.
  The black line on a bar is the time that test gives: the length of a part of
  the test, divided by its questions. For Calculus it is the part without a
  calculator.
- **Mistakes you made more than once**: up to three, those you made most often
  first. This is a count and does not show a habit: with a few wrong answers in
  a skill, nearly everyone makes one of its mistakes twice. For Cybersecurity
  only one wrong option in five names its mistake, so few show there. **Read the
  sheet** shows how to avoid it.
- **After a break of a week**: how often you were right when a skill came back
  after 7 days or more.
- **Every skill**: the weakest is on top, by its **Strength**. **Right** and
  **Time** are from questions that were new to you in the last 8 weeks, and
  **Level** is the one asked most. **All answers** counts every answer, old ones
  too, and those of mock exams.

The page of a skill has its levels, its time and its mistakes. It does not say
whether you got better at it: one skill gets only a few new questions in 4
weeks.

Under five answers, the page gives a count and no percentage.

The numbers cannot tell what result you will have in the exam. The questions are
not those of the exam, and you answer them without its pressure. They also
cannot tell why something changed: a new unit or tired evenings look the same as
forgetting.

## When something looks wrong

While you use the Trainer, on any of its pages. The rows about losing an answer
come first.

| The Trainer says | What to do |
| --- | --- |
| This answer is not saved yet. Do not close the app. | Free some space on this device, then press **Try again**. If you close the app first, this answer is lost. |
| Your last answer is not saved. If the app closes before it is, that answer is lost. | Press **Stay**. Free some space, then press **Try again**. |
| Your last answer or change is not saved yet. Do not close the app. | Free some space, then press **Try again**. |
| The end of this set is not saved yet. | Free some space, then press **Try again**. Your answers are saved. |
| This change is not saved yet. | On **Settings** or **Start**, press **Try again**. |
| Your progress could not be opened. Nothing was deleted. | Press **Try again**. If it stays, free some space and restart the device. Do not uninstall the app or delete its files: that deletes your progress. |
| The set did not start, because it could not be saved.<br>The questions did not start. | Free some space, then press **Try again**. |
| The set length could not be saved. | Free some space, then choose the length again. |
| This question could not be loaded. Your progress is safe. | Press **Try again**. If it stays, press **Another question**, or **Leave** and start a new set. |
| This question is not in this version of the app. | Press **Next**: another question comes. The missing one came from a pack that is gone, or from another version. |
| The pack with your last question has not loaded yet. This is another question. | Nothing. Go on with this one. |
| Nothing is left of the skills you chose. | You have flagged their last question. Press **Choose skills** and choose others, or **All skills**. |
| Next up stays on until your answer is saved. | Free some space, then press **Try again**. After that, move the switch. |
| This question is not in this version of the app. Leave, and start a new set. | Do that. The question came from a pack that is gone, or from another version. |
| Your sets now include …, more often until it has caught up. | At first up to two questions in three come from this program, also when skills of another are due. Keep it, or press **Turn it off**. **Settings** switches it on again. |
| No program is switched on. | Turn one on in **Settings**. |
| There are no questions for the programs that are switched on.<br>There are no sheets for the programs that are switched on. | Turn on another program in **Settings**. |
| This copy of the app has no Trainer questions. | Ask the person who gave you the file for another one. |
| The star could not be saved.<br>The flag could not be saved.<br>The reset could not be saved. Everything still counts.<br>Not every question could be saved. | Free some space, then press **Try again**. The last one is about mock exam results. |
| This sheet could not be loaded.<br>The question could not be opened.<br>The mock exams could not be read. Nothing was changed. | Press **Try again**. If it stays, restart the app. |
| Some questions could not be opened, so a mistake may be missing here. | The other numbers are right. Open **Progress** again later. If it stays, restart the app. |
| This sheet is not in this version of the app. | Choose another under **Sheets**. If your other device has it, [update](#update) this one. |
| Not listed: … that this copy of the app cannot read. | [Update](#update) the app. Those mock exams stay as they are. |

Messages about the folder are on **Settings**, **Sync**. Some also show on
**Start**, with a button that takes you there.

| The Trainer says | What to do |
| --- | --- |
| Looking at the folder… | Wait a moment. |
| Progress stays on this device. | Sync is off. To turn it on, press **Choose folder**. |
| Up to date. | Nothing. The folder has everything from this device. Syncthing shows whether your other devices have it yet. |
| Up to date. Last answers from …: …. | The same as above. |
| The folder does not have everything from … yet. That device puts it there itself, or this one does within a day.<br>The folder does not have everything from … other devices yet. They put it there themselves, or this one does within a day. | Nothing has to be done. You see this after the folder was emptied or made again: this device still holds what the other device wrote, and the folder does not yet. To have it written now, press **Write everything I have**. |
| Syncthing does not seem to sync this folder yet. | The folder holds everything from this device, but nothing copies it. In Syncthing, share the folder with your other device. If you deleted it and made it again, do what the row **The sync folder is not there** below says about Syncthing. Nothing is wrong if you use the folder without Syncthing or, on Android, if it lies inside a folder that Syncthing already shares: the phone shows the line then too. |
| Your latest progress goes into the folder in a moment. | Wait a few seconds, with the app open. |
| Some progress from … has not arrived (… records). Syncthing may still be copying. | Open Syncthing on both devices and wait. If it stays, press **Write everything I have** on the other device. |
| Some progress from … has not arrived (1 record). Syncthing may still be copying. | The same as above. |
| You chose a sync folder. It is not in use yet. | Press **Look at it**, then **Use this folder**, **Choose another** or **Do not sync**. |
| The sync folder is not there. Your progress is safe on this device. | If the folder still exists, press **Choose folder** and pick it again. If it was deleted, make it again. Then, in Syncthing on this device, remove the folder and accept it again when the other device offers it, with the same path. If no offer comes within a minute, restart Syncthing on this device: on the computer **Actions**, **Restart**; in Syncthing-Fork **Exit**, then open it again. Until you do, Syncthing says “folder marker missing” and copies nothing. Then press **Choose folder**: the Trainer fills it again. |
| Android withdrew access to the folder, or the folder was deleted. Your progress is safe on this device. | Press **Allow again** and pick `apcy-sync`. If `apcy-sync` is no longer there, it was deleted: follow the row **The sync folder is not there** above, with **Allow again** in place of **Choose folder**. |
| This app may not open the sync folder. Your progress is safe on this device. | Check that your user may read and change the folder, then press **Choose folder**. |
| Could not write to the folder. Will try again. | Press **Details** and see the lines below. |
| Progress from the folder could not be saved on this device. Will try again. | Free some space on this device. Press **Details** for more. |
| The app can read the folder but may not change it. Check the permissions of the folder. | Let your user change the folder. On the phone, choose the folder again. |
| The disk is full. Free some space on this device. | Delete files you do not need. |
| The system reported an error with the disk or the folder. | Choose a folder on the device itself, not on a USB stick or network drive. If nothing is waiting to be saved, restart the app. |
| Your progress is saved on this device in the meantime. | Nothing is lost. |
| What this device already had is safe, and the new files stay in the folder. | Nothing is lost. Free some space, and the Trainer reads them again. |
| Last time it worked: …. | For your information. |
| It has not worked since the app was opened. | Check the folder and its permissions. |
| Another device uses a newer Trainer. Its new records are kept but not counted here. | [Update](#update) this device. |
| This device’s clock looks wrong. Review dates may be off. | Set the date and time to automatic in the system's settings. |
| This day has passed. | Change or remove that exam date. |
| No other device has written here yet. If one has, check that you chose the same folder on both, not one above or inside it. | Check that both Trainers use `apcy-sync` and that Syncthing shows the folder as up to date on both. |
| It already holds progress. If you use it, that progress is added to yours. | Press **Use this folder**. |
| It holds files from another device, but no answers yet. If you use it, new ones are added to yours. | Press **Use this folder**. |
| This folder is inside the sync folder. Choose the folder that contains `v1`, not `v1` or a folder in it. | Choose `apcy-sync` itself. |
| This folder belongs to Syncthing itself. Choose `…` instead. | Choose the folder it names, usually `apcy-sync`. |
| The sync folder is inside this one. Choose `…` instead. | Choose the folder it names. |
| Nothing in it was used or changed. Choose it again, or choose another. | Check the folder's permissions, then choose again. |
| The name could not be saved. The old one is still in use. | Try **Rename** again. |
| Done. The folder now has everything this device has. | Nothing. |
| Not everything could be written. The line at the top says why. | Follow the row for that line. |
| The folder chooser did not open. | Press **Try again**. If it fails, restart the app. |
| Syncing could not be stopped. The folder is still in use. | Press **Try again**. If it fails, restart the app. |
| This copy of the app runs in a browser, which cannot open a sync folder. Progress stays in this browser. | Use the AppImage or the APK. |
| This device now has your progress from …. | Nothing. Press **OK**, or start a set. |
| The licences could not be opened. | Press **Try again**. If it fails, restart the app. |
| The pack with your last question has not loaded yet. Try Continue later, or start a new set. | Wait for Syncthing, or start a new set. |

On **Settings**, **Question packs**:

| The Trainer says | What to do |
| --- | --- |
| No packs yet. | Nothing, unless you added one. Then check that it is in `packs` inside the sync folder and that its name is small letters and digits ending in `.json`. |
| It is not complete yet. The app waits ten minutes for the rest. | Wait. The file then loads, or the app says why not. If you wrote it yourself, look for a missing comma, quote or bracket. |
| It is larger than 1 MB. | Split it into two packs. |
| Only 20 packs load at once. Remove one to make room. | Delete a pack you no longer need. |
| It is cut short or not valid JSON. Copy it again. | Copy the file again. If you wrote it yourself, look for a missing comma, quote or bracket. |
| The file could not be read from the folder. | Check its permissions and copy it again. |
| It holds letters or symbols that are not plain ASCII. Replace curly quotes and accented letters with plain ones, or write them as `\u` escapes. | Do that, also for long dashes. |
| The name “…” appears twice in one place. | Remove one of the two. |
| It is not a question pack that this version of the app reads. | Start from the example. The top of the file has exactly `format`, `id`, `items` and `sheets`; `format` is `1` and `sheets` is `[]`. |
| The pack calls itself “…” and the file is named “…”. The two must match. | Make `id` and the file name the same. |
| It holds … questions. A pack holds 500 at most. | Split it. |
| It holds no questions. | Add at least one under `items`. |
| It holds focus sheets. A pack holds questions only. | Make `sheets` empty: `[]`. |
| … has a figure. Packs cannot hold figures. | Remove the figure. A table may serve. |
| … is for the skill “…”, which this app does not have. | Correct the `skill` id. The device that shows this may also need an update. |
| … needs an id of the form “x-…-001”. | Number the ids as shown. |
| Two questions have the id “…”. | Give each question its own id. |
| … has no “…”. | Add that field. Compare with the example. |
| … has “…”, which packs do not have. | Remove that field. |
| …: “…” is not filled in the way the app expects. | Compare that field with the example. |
| … needs exactly one correct option. | Mark one option `true` and the others `false`. |
| …: feedback names an option by its letter. The order of the options changes, so say what the option says. | Rewrite that feedback without letters. |
| … has a table row with more or fewer cells than the table has columns. | Give every row as many cells as there are columns. |
| … has line numbers that do not go up, or a first number for a table without them. | Correct the table's line numbers. |
| … has a diagram with a step that is missing or named twice. | Give each step one name, and join only steps that exist. |
| … has a formula the app cannot draw: …. | Write the formula more simply. |
| The app could not read it. | Copy the file again and check it against the example. |

Other troubles:

- **Nothing arrives on the other device.** Open Syncthing on both. The folder
  must be shared with the other device, be **Send & Receive** on both, and show
  no error. On the phone, check
  [the settings that keep it running](#keep-syncthing-running-on-the-phone). Then check that both
  Trainers name the same folder under **Location** on **Sync**.
- **The other device is missing older answers**, or you emptied the folder.
  Press **Write everything I have** on the device that has them. If the folder
  itself was deleted, first follow the row **The sync folder is not there**
  above.
- **The Trainer on the phone says the system WebView is too old.** Update
  Android System WebView, or the phone's system.

## What is stored, and how to remove it

The Trainer stores your answers and their times, your settings, goals, stars and
flags, and each device's name. It sends none of it anywhere.

| Where | What |
| --- | --- |
| Computer: `~/.local/share/dev.apcyprep.practice/` | Trainer progress, mock exam attempts, settings, the chosen folder |
| Computer: `~/.cache/dev.apcyprep.practice/` | A font cache |
| Computer: `Downloads` | Files you saved yourself: exports and printouts |
| Phone: the app's private storage | Trainer progress, settings, the chosen folder. It is left out of backups and phone transfers. |
| Both: the sync folder | `v1/`: answers, results and settings of every device. `reports/`: each device's weak skills, last missed questions and goals. `packs/`: your packs. `app/`: new APK files, if someone puts them there. |

**Settings**, **Reset progress** makes old answers stop counting, here and on
every device you sync with. They stay in the files, but you cannot make them
count again.

To keep a copy of your Trainer record to read, on the computer open
**Progress** and press **Save to Downloads** at its end. The app cannot load this file
again, so it is not a backup. To move to a new device, share progress with it
first.

To remove everything:

1. In Syncthing, remove the folder on both devices. This leaves the files where
   they are.
2. Delete `Documents/apcy-sync` on the computer and on the phone. If
   Syncthing kept old versions of files, as Syncthing-Fork does unless you turn
   it off, they are inside that folder and go with it.
3. On the computer, close the app. Delete the AppImage and run:

   ```sh
   rm -r ~/.local/share/dev.apcyprep.practice ~/.cache/dev.apcyprep.practice
   ```

   If you started it with `--appimage-extract-and-run`, also delete the folders
   in `/tmp` whose names start with `appimage_extracted_`.

4. On the phone, uninstall **Trainer**. Delete the APK file.
5. Delete any files you saved in `Downloads`.
6. Uninstall Syncthing if you use it for nothing else.
