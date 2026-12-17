# Topic 5.3 practice

Choose one answer for each question.

## Question 1

<p>An AES decryption tool already has all the file format settings it needs. Which pair of inputs does it use to recover the original file contents?</p>

<p><strong>A.</strong> The original plaintext and a file name</p>

<p><strong>B.</strong> The ciphertext and its digest</p>

<p><strong>C.</strong> The plaintext and a secret key</p>

<p><strong>D.</strong> The ciphertext and the correct key</p>

## Question 2

~~~text
openssl enc -aes-128-cbc -e -in index.txt -out lessons.bin
~~~

<p>The operator supplied a password when prompted and the command succeeded. Which entry accurately records the operation in the file protection log?</p>

<p><strong>A.</strong> Decrypted index.txt and saved the result in lessons.bin</p>

<p><strong>B.</strong> Encrypted lessons.bin and saved the result in index.txt</p>

<p><strong>C.</strong> Encrypted index.txt and saved the result in lessons.bin</p>

<p><strong>D.</strong> Decrypted lessons.bin and saved the result in index.txt</p>

## Question 3

<p>Leah Neri protects an archive with symmetric encryption and sends a copy to Asha Flint. Which key decrypts the archive?</p>

<p><strong>A.</strong> Leah Neri's public key</p>

<p><strong>B.</strong> The shared secret key</p>

<p><strong>C.</strong> Asha Flint's private key</p>

<p><strong>D.</strong> Leah Neri's private key</p>

## Question 4

<p><strong>Hardware limits</strong></p>

<p>The archive unit accepts 16-byte data blocks. An encryption run may take up to 60 seconds.</p>

<p><em>Same file and hardware in both trials</em></p>

<table>
<thead><tr><th>Setting</th><th>AES key length</th><th>Time</th></tr></thead>
<tbody>
<tr><td>Current</td><td>128 bits</td><td>42 seconds</td></tr>
<tr><td>Proposed</td><td>256 bits</td><td>54 seconds</td></tr>
</tbody>
</table>

<p>An AI assistant advises keeping the current key size because the proposed change would require replacing the storage hardware. Which assessment of that advice is supported?</p>

<p><strong>A.</strong> Keep the current setting because a longer key doubles the block size.</p>

<p><strong>B.</strong> Replace the hardware because a longer key changes AES to a stream cipher.</p>

<p><strong>C.</strong> Keep the hardware because the data blocks still fit and the trial met the deadline.</p>

<p><strong>D.</strong> Keep the current setting because a slower run means the new key offers less protection.</p>
