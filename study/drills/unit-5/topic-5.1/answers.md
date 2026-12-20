# Topic 5.1 answers

## Question 1 • C

<p>A buffer is the memory reserved for the caption. Copying past the end of that space can overwrite neighboring memory and cause the crash.</p>

<p>Shortening the caption to fit or rejecting it before copying avoids writing beyond the buffer. Using the last byte still keeps the write within the reserved space.</p>

<p><strong>A.</strong> Shortening the caption before copying it into the reserved space keeps the write within bounds.</p>

<p><strong>B.</strong> Rejecting the caption before copying it avoids the write.</p>

<p><strong>C.</strong> Copying beyond the reserved space can overwrite neighboring memory and crash the program.</p>

<p><strong>D.</strong> The last byte of the space is still inside the buffer.</p>

## Question 2 • A

<p>An intruder inherits the guest account’s rights. Read access alone is enough to reveal a proof before publication, even if its text stays intact.</p>

<p>Follow the Guest row across the table. Editing the proof requires a write permission. The guest has no access to print instructions, and the administrator alone can change who has access.</p>

<p><strong>A.</strong> The guest has read access to the proof.</p>

<p><strong>B.</strong> The proof entry withholds the right to edit.</p>

<p><strong>C.</strong> The guest has no access to the instructions.</p>

<p><strong>D.</strong> Changing access settings requires rights the guest lacks.</p>

## Question 3 • D

<p>The report establishes a likely disclosure of highly sensitive information. That warrants a high risk rating for confidentiality. Integrity would be at stake if someone could change records, and availability would be at stake if staff lost access. The exposed view allows neither action.</p>

<p><strong>A.</strong> The exposed view permits reading, and the data are highly sensitive.</p>

<p><strong>B.</strong> The view cannot remove files or deny access to staff.</p>

<p><strong>C.</strong> The rating reflects the severity, but the view permits no edits.</p>

<p><strong>D.</strong> Likely disclosure of highly sensitive records supports high confidentiality risk.</p>

## Question 4 • B

<p>The second reader reached the same discussion independently. That supports stored cross-site scripting, where a saved comment can deliver a script to later visitors. A reflected script carried by the original link would depend on that request.</p>

<p>Extra text in a link could be ordinary page information. Both types can run immediately in a browser and reach session information, so neither timing nor browser access settles the source.</p>

<p><strong>A.</strong> Extra material in a link is consistent with the script arriving in that link.</p>

<p><strong>B.</strong> A second reader sees the effect without using the link in question.</p>

<p><strong>C.</strong> Both forms run in a browser and can affect information held there.</p>

<p><strong>D.</strong> The timing is compatible with either delivery route.</p>
