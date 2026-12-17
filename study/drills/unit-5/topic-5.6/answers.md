# Topic 5.6 answers

## Question 1 • C

<p>Opening the decoy is unusual because nobody needs it for routine work. Even a brief or accidental opening triggers an alert. The account, time and device help an analyst investigate what happened.</p>

<p>Those details are recorded only when the decoy opens. A thief who copies just the real list can leave the decoy silent, even on an unfamiliar device.</p>

<p><strong>A.</strong> The visitor opens the monitored file along with the other lists.</p>

<p><strong>B.</strong> Closing the decoy quickly does not undo the open event.</p>

<p><strong>C.</strong> The intruder can copy the real list without ever opening the decoy.</p>

<p><strong>D.</strong> An accidental opening still triggers the alert during normal hours.</p>

## Question 2 • D

<p>Compare each digest with the entire reference digest. Only seats.csv matches all the way through. That is strong evidence the contents still match, even though the names and file extensions differ.</p>

<p>The other three digests differ from the unchanged baseline, so those copies changed. With no edits scheduled, investigate the changes. A mismatch alone cannot tell you who changed a file or why.</p>

<p><strong>A.</strong> The boats.txt digest starts with 28b0, unlike the reference.</p>

<p><strong>B.</strong> The catalog.log digest starts with ee5d, unlike the reference.</p>

<p><strong>C.</strong> The loans.csv digest starts with d21e, unlike the reference.</p>

<p><strong>D.</strong> The full digest for seats.csv matches the reference digest.</p>

## Question 3 • C

<p>Start with the sensitive loans. Someone can copy a record without changing its digest or opening a nearby decoy. The paid service records the actual transfer as it happens, so spend the single subscription there.</p>

<p>The poster requirement allows a nightly comparison with approved contents. A decoy cannot tell whether someone changed a poster, and spending the subscription on posters would leave loan transfers unmonitored.</p>

<p><strong>A.</strong> Digest checks can miss copies that leave the loan records unchanged.</p>

<p><strong>B.</strong> A decoy does not record transfers of the actual loans or changes to posters.</p>

<p><strong>C.</strong> The service covers loan transfers and the daily comparison detects changes to posters.</p>

<p><strong>D.</strong> The paid service would cover the public posters while actual loans could be copied silently.</p>

## Question 4 • A

<p>Events 1 and 3 both mention script tags. The field rules make the difference. A programming example may contain tags as text. A title should contain plain text, so the rejected title in event 1 warrants investigation.</p>

<p>The comment exceeded its length limit and the last title contained plain text. Neither entry reports script tags. The rejection records a possible attempt without showing that a script ran.</p>

<p><strong>A.</strong> The title field expects plain text and the entry contains unexpected script tags.</p>

<p><strong>B.</strong> The comment field expects plain text, but the log reports a length violation without a script indicator.</p>

<p><strong>C.</strong> The example field accepts script tags as text for the programming lesson.</p>

<p><strong>D.</strong> The title contains ordinary text, with no reported script markup.</p>
