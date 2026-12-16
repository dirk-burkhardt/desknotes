# Privacy

DeskNotes for Google Notes processes notes exclusively on the user's computer. The project operates no server, contains no telemetry and sends no data to the developer or to third parties.

## Data that is read

DeskNotes uses the accessibility interface of Windows to read the title, text, checklists and colour of the notes that are shown with the chosen label in the notes window. Notes without this label are not transferred. Passwords, cookies and credentials are neither read nor stored.

Technically, the accessibility interface also allows other windows to be read. DeskNotes limits itself to the notes window that it has opened or a window with the title of Google Keep. Within that window, it reads only the page `https://keep.google.com`. To find the notes window, DeskNotes compares the titles of open browser windows without storing them.

## Data that is stored

The folder `%LOCALAPPDATA%\DeskNotes` contains the notes that were read last, the positions of the desktop notes and the settings. The files are not encrypted and are protected by the Windows user account. Deleting the folder removes all data of DeskNotes. The notes at Google are not affected.

## Diagnosis

DeskNotes stores the technical structure of the page that was read last as `diagnosis.txt` in the data folder. The file contains element types, CSS classes, colours and text lengths, but no content. Technical errors are recorded in `desknotes.log`. Neither file is sent automatically.

## Google

Google Keep is opened in the normal browser. Google's privacy policy applies to its use.
