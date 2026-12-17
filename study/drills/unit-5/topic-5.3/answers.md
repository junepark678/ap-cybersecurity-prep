# Topic 5.3 answers

## Question 1 • D

<p>Decryption starts with ciphertext and uses the correct key to recover plaintext. Starting with plaintext and a key would describe encryption, the reverse operation. A file name labels the data and a digest helps check for changes. Neither can replace the key.</p>

<p><strong>A.</strong> The plaintext is the result the user wants to recover.</p>

<p><strong>B.</strong> A digest can help check for changes but cannot unlock the contents.</p>

<p><strong>C.</strong> Combining plaintext with a key describes the encryption step.</p>

<p><strong>D.</strong> Decryption takes the encrypted form and the key needed to reverse the transformation.</p>

## Question 2 • C

<p>Read the command in three parts. The -e flag selects encryption, -in names index.txt as the source and -out names lessons.bin as the destination. The password supplies the information OpenSSL uses to derive the AES key.</p>

<p>Check both the operation and the file names. A log entry can name the right operation while reversing the source and destination.</p>

<p><strong>A.</strong> The operation flag requests encryption.</p>

<p><strong>B.</strong> The input and output names are reversed.</p>

<p><strong>C.</strong> The encryption flag and both file arguments match this entry.</p>

<p><strong>D.</strong> Both the operation and the file direction are reversed.</p>

## Question 3 • B

<p>The word symmetric determines the key choice. Asha needs the same secret Leah used for the archive, so both people must protect that secret.</p>

<p>Public and private keys work in pairs in asymmetric encryption. Sending a copy of the archive to someone else does not change how Leah encrypted it.</p>

<p><strong>A.</strong> The archive was protected with a symmetric key that works in both directions.</p>

<p><strong>B.</strong> Decryption uses the same secret that encrypted this archive.</p>

<p><strong>C.</strong> A private key from Asha’s pair would belong to an asymmetric system.</p>

<p><strong>D.</strong> A private key from Leah’s pair is unrelated to the shared secret.</p>

## Question 4 • C

<p>Test the hardware claim against two separate requirements. AES always processes 16-byte blocks. Moving from a 128-bit key to a 256-bit key changes neither the block size nor the kind of cipher.</p>

<p>The proposed setting took 54 seconds, inside the 60-second limit. The extra time is a performance cost. A longer AES key can increase the work required to guess it even when encryption runs more slowly.</p>

<p><strong>A.</strong> AES keeps a 128-bit block even when the key length doubles.</p>

<p><strong>B.</strong> Changing key length does not turn a block cipher into a stream cipher.</p>

<p><strong>C.</strong> AES still uses 16-byte blocks, and the new run finished inside the allowed time.</p>

<p><strong>D.</strong> The extra processing time does not indicate weaker encryption.</p>
