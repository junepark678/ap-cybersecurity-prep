# Topic 5.4 answers

## Question 1 • A

<p>Follow the direction of the notice. Ren uses Kim’s public key so Kim can open it with the matching private key. Kim’s public key handles the sending step, and neither half of Ren’s pair is needed to recover a notice addressed to Kim.</p>

<p><strong>A.</strong> Kim is the intended recipient and holds the matching private key.</p>

<p><strong>B.</strong> Kim’s public key is used to prepare the encrypted notice.</p>

<p><strong>C.</strong> Ren’s private key belongs to the sender’s pair.</p>

<p><strong>D.</strong> Ren’s public key would be used to direct a confidential notice to Ren.</p>

## Question 2 • B

<p>The genrsa command creates a new 2048-bit RSA pair. It writes one private-key file, ./library.key, which also contains the public components. Keep that file private.</p>

<p>Exporting the public key separately would require another step using the existing pair. Encryption and decryption would each need input data to transform.</p>

<p><strong>A.</strong> The command creates new material and supplies no existing key to export.</p>

<p><strong>B.</strong> The generation command selects RSA and gives the size as 2048 bits.</p>

<p><strong>C.</strong> There is no plaintext input or encryption request.</p>

<p><strong>D.</strong> There is no encrypted input or decryption request.</p>

## Question 3 • C

<p>Compare keys within each algorithm. Among the RSA settings, 4 has the longer key and provides stronger protection. Among the AES settings, 2 has the longer key. The bit counts alone cannot rank either RSA setting against AES.</p>

<p>For AES, each extra key bit doubles the number of possible values. With a uniformly chosen key and distinct guesses, the average search covers about half those values. Halving the bit count would shrink the search space far more.</p>

<p><strong>A.</strong> A 2048-bit RSA key and a 256-bit AES key use different algorithms, so the counts cannot rank them.</p>

<p><strong>B.</strong> Even the largest number in the table cannot establish how RSA compares with AES.</p>

<p><strong>C.</strong> Both settings use RSA and setting 4 has the longer key.</p>

<p><strong>D.</strong> Within AES, setting 1 has the shorter key.</p>

## Question 4 • D

<p>The first sender used the old public key, so the copied private key still opens that message. Generating a replacement pair cannot change which key a sender used. The second sender used the replacement public key, whose private partner the intruder lacks.</p>

<p>This is why replacing a compromised pair also requires getting the new public key to senders. Using the same recipient name tells you little about which pair protected a message.</p>

<p><strong>A.</strong> The two messages were encrypted under different pairs.</p>

<p><strong>B.</strong> Replacing keys does not change what the copied key can decrypt.</p>

<p><strong>C.</strong> The intruder lacks the private half of the new pair.</p>

<p><strong>D.</strong> The copied private key still matches the public key used by the first sender.</p>
