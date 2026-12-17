# Topic 5.4 practice

Choose one answer for each question.

## Question 1

<p><strong>Request from Kim Soto</strong></p>

<p>Please use public-key encryption for the notice. We each have our own key pair.</p>

<p>Ren Mori responds to the request. Ren sends a confidential notice to Kim. Which key decrypts the notice?</p>

<p><strong>A.</strong> Kim's private key</p>

<p><strong>B.</strong> Kim's public key</p>

<p><strong>C.</strong> Ren's private key</p>

<p><strong>D.</strong> Ren's public key</p>

## Question 2

~~~text
openssl genrsa -out ./library.key 2048
~~~

<p>What operation does the displayed command perform?</p>

<p><strong>A.</strong> Export the public part of an existing 2048-bit RSA pair</p>

<p><strong>B.</strong> Generate a new 2048-bit RSA key pair</p>

<p><strong>C.</strong> Encrypt a file with a 2048-bit RSA public key</p>

<p><strong>D.</strong> Decrypt a file with a 2048-bit RSA private key</p>

## Question 3

<p><em>Candidate settings</em></p>

<table>
<thead><tr><th>Setting</th><th>Algorithm</th><th>Key length</th></tr></thead>
<tbody>
<tr><td>1</td><td>AES</td><td>128 bits</td></tr>
<tr><td>2</td><td>AES</td><td>256 bits</td></tr>
<tr><td>3</td><td>RSA</td><td>2048 bits</td></tr>
<tr><td>4</td><td>RSA</td><td>4096 bits</td></tr>
</tbody>
</table>

<p>A report ranks the settings by protection against key guessing, using the printed bit counts alone. Which comparison can the report justify?</p>

<p><strong>A.</strong> Setting 3 is stronger than setting 2.</p>

<p><strong>B.</strong> Setting 4 is stronger than setting 2.</p>

<p><strong>C.</strong> Setting 4 is stronger than setting 3.</p>

<p><strong>D.</strong> Setting 1 is stronger than setting 2.</p>

## Question 4

<p>After a private key was copied without permission, Crocusmere Theater generated a replacement pair. One sender used the old public key for a new message. A second sender used the new public key. The intruder obtained both messages and has just the copied private key. What can the intruder recover?</p>

<p><strong>A.</strong> Both messages because the recipient is the same</p>

<p><strong>B.</strong> Neither message because the theater replaced its keys</p>

<p><strong>C.</strong> The second message because the new pair is active</p>

<p><strong>D.</strong> The first message because it uses the old pair</p>
