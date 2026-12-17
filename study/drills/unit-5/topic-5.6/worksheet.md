# Topic 5.6 practice

Choose one answer for each question.

## Question 1

<p>A decoy looks like a customer list. Routine work never requires opening it. Each time someone opens the decoy, an alert immediately reports the account, time and device. Which activity could escape this alert?</p>

<p><strong>A.</strong> A visitor opens several lists in the folder, including the decoy.</p>

<p><strong>B.</strong> An editor opens the decoy and closes it without reading further.</p>

<p><strong>C.</strong> An intruder copies the real list from an unfamiliar device.</p>

<p><strong>D.</strong> A staff member opens the decoy by mistake during working hours.</p>

## Question 2

~~~text
index.txt - 03596fe94bf2ebeb4b732b73bdd132bf71f38e9b74a88e605c1571185a2014a2
boats.txt - 28b0be9df9b439f57d8dc23dc88a36fab876e050402b76638c31a90b8e0c59bd
catalog.log - ee5d5d0a3db70a8bf3dbe6b4a77ccdbdd11182c7634fef0f1f9baecf5e77ad47
loans.csv - d21e354aa46247c49c38ccd0825060d31955e43a6ea9e3daa8ed6bc85424650c
seats.csv - 03596fe94bf2ebeb4b732b73bdd132bf71f38e9b74a88e605c1571185a2014a2
~~~

<p>Four lab files began as exact copies of index.txt. The lab kept index.txt unchanged as a trusted reference. No edits were scheduled. Which entry should the monitor report as a match based on the current SHA-256 digests?</p>

<p><strong>A.</strong> index.txt matches boats.txt</p>

<p><strong>B.</strong> index.txt matches catalog.log</p>

<p><strong>C.</strong> index.txt matches loans.csv</p>

<p><strong>D.</strong> index.txt matches seats.csv</p>

## Question 3

<p><strong>Pinecross Library monitoring requirements</strong></p>

<p>Track transfers of sensitive loan records as they happen. Check public posters each day for changes. Funds cover a paid service for one collection. Local tools are available at no charge.</p>

<p><em>Available monitoring</em></p>

<table>
<thead><tr><th>Tool</th><th>Capability</th></tr></thead>
<tbody>
<tr><td>Paid data loss prevention service</td><td>Records transfers of the selected collection immediately</td></tr>
<tr><td>Local digest check</td><td>Compares current and approved contents each night</td></tr>
<tr><td>Local decoy</td><td>Alerts when a planted file is opened</td></tr>
</tbody>
</table>

<p>Which proposal meets both monitoring requirements within the budget?</p>

<p><strong>A.</strong> Run the local digest check on loans and on posters.</p>

<p><strong>B.</strong> Place a local decoy beside the loans and another beside the posters.</p>

<p><strong>C.</strong> Use the paid service for loans and check poster digests.</p>

<p><strong>D.</strong> Use the paid service for posters and place a decoy beside loans.</p>

## Question 4

<p><em>Kitewater College submission rules</em></p>

<table>
<thead><tr><th>Field</th><th>Expected content</th></tr></thead>
<tbody>
<tr><td>Title</td><td>Plain text</td></tr>
<tr><td>Comment</td><td>Plain text</td></tr>
<tr><td>Example</td><td>Programming examples displayed as text, including script tags</td></tr>
</tbody>
</table>

<p><em>Application events on study-02</em></p>

~~~text
1  Apr 14 09:11:03 study-02 forms[81]: Title rejected, script tags detected
2  Apr 14 09:11:40 study-02 forms[81]: Comment rejected, length limit exceeded
3  Apr 14 09:12:02 study-02 forms[81]: Example accepted, script tags detected
4  Apr 14 09:12:19 study-02 forms[81]: Title accepted, plain text
~~~

<p>Which event should the analyst flag as evidence of a possible cross-site scripting attempt in a field reserved for plain text?</p>

<p><strong>A.</strong> Event 1</p>

<p><strong>B.</strong> Event 2</p>

<p><strong>C.</strong> Event 3</p>

<p><strong>D.</strong> Event 4</p>
