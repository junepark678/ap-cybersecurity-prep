# Topic 5.1 answers

## Question 1 • C

<p>A buffer reserves a finite region of memory. If the program keeps writing after that region fills, the extra data can overwrite neighboring memory. This is a buffer overflow and can crash the program.</p>

<p>Look at which boundary the input crosses. Directory traversal reaches outside an allowed folder. Injection changes a database query, and stored cross-site scripting runs saved code in a visitor’s browser.</p>

<p><strong>A.</strong> Database instructions supplied through input describe injection.</p>

<p><strong>B.</strong> A stored script runs in the browser, without requiring a memory overwrite.</p>

<p><strong>C.</strong> The buffer sets a boundary that the write exceeds.</p>

<p><strong>D.</strong> A request outside a folder concerns file paths.</p>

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
