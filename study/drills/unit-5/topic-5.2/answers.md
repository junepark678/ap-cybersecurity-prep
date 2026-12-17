# Topic 5.2 answers

## Question 1 • B

<p>A cryptography policy covers how keys are generated, used and stored. Repair deadlines, the timing of assessments and approved testing tools belong in a web application security policy.</p>

<p><strong>A.</strong> Repair deadlines govern how the web team responds to flaws.</p>

<p><strong>B.</strong> Protecting key material includes controlling its storage location.</p>

<p><strong>C.</strong> An assessment schedule concerns web application security.</p>

<p><strong>D.</strong> The choice of testing tools concerns how an application is assessed.</p>

## Question 2 • D

<p>While the roster is open, the editor handles readable data. It can allow staff to change seat assignments while keeping other fields read-only. That is how permissions protect data in use.</p>

<p>The office and backup drives hold data at rest. The connection protects data in transit. Once the editor displays the roster, drive and connection encryption alone cannot decide which fields a staff member may change.</p>

<p><strong>A.</strong> The saved copy is data at rest.</p>

<p><strong>B.</strong> The network transfer carries data in transit.</p>

<p><strong>C.</strong> The copy on the backup drive is another stored copy.</p>

<p><strong>D.</strong> The editor presents readable data in use and can enforce field permissions.</p>

## Question 3 • A

<p>Skip the first dash, which marks a regular file. Read the remaining characters in groups of three. The owner and group each start with <code>rw-</code> and others have <code>---</code>.</p>

<p>In <code>ug-w</code>, the letters u and g select both owner and group. Removing write access leaves <code>r--</code> for each. The final triplet stays unchanged.</p>

<p><strong>A.</strong> Both write bits disappear, and the read bits remain for owner and group.</p>

<p><strong>B.</strong> The group would still have write permission.</p>

<p><strong>C.</strong> The owner would still have write permission.</p>

<p><strong>D.</strong> This is the original mode with both write bits present.</p>

## Question 4 • A

<p>Follow the notes to their destination. Saving them in a Public file would expose Restricted details to readers with a lower clearance. The star property blocks this write down.</p>

<p>The simple security property limits reads above a user’s level. Ren’s read was at the same level. The archive enforces confidentiality through assigned levels, even if a file owner would approve the change.</p>

<p><strong>A.</strong> Saving Restricted notes in a Public file would let information flow down to a lower level.</p>

<p><strong>B.</strong> Bell-LaPadula protects confidentiality and permits writes to higher levels.</p>

<p><strong>C.</strong> Letting the file owner decide would describe discretionary access control.</p>

<p><strong>D.</strong> Ren requested a write. No Public user requested a read of the script.</p>
