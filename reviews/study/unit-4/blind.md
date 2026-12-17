# Unit 4 independent clean-room verdict for issue 57

A uses 864752a4b6e59de555ee0281e0e4eb2157fcc240. B uses 4ac489d91186e9bcd0e7f125c12b45dc1fb3f279. The comparison base is d85d58b0253423699a65c401a500ebfc9bb653f4. All line numbers below refer to the respective commit's study/guides/unit-4.md.

## Independent answers recorded before viewing either key

I extracted only the numbered questions between each **Check yourself** label and the next bold label using git show and extract.py. I consulted the scenario evidence preceding A's questions for the ratings, local rules, maintenance and event records. I have not opened the answer lists. The labels identify topic and question in source order.

### A · 4.1

1. **A4.1.1** The notebook is a personal computer for one editor doing everyday work and acts as a server when it responds to audio requests. The notebook form also makes it mobile.
2. **A4.1.2** Trojan describes the deceptive presentation. A keylogger captures the typed information, a form of spyware.
3. **A4.1.3** Impact increases because deletion now loses the only copy and disclosure breaks confidentiality. Physical access likelihood can stay low. Reassess the combined risk.
4. **A4.1.4** An unprotected firmware setup can still permit a different boot source, potentially circumventing installed OS controls. Autorun only concerns what starts when media are inserted into a running system.

### A · 4.2

1. **A4.2.1** The enrollment digest depends on both the password and its original salt. A new salt changes the input, so the stored and recomputed results almost certainly differ. Reuse the account's saved salt and settings to verify.
2. **A4.2.2** Credential stuffing under the course convention. The detector identified matching manufacturer-supplied pairs for devices. Spraying involves a common guess across identities.
3. **A4.2.3** Two kinds, knowledge twice and biometrics once. Removing the fingerprint leaves one kind and ends MFA.
4. **A4.2.4** No. The fourth failure at 09:04 starts a ten-minute lock through 09:14. The live service's limit cannot affect local comparisons against copied records.
5. **A4.2.5** Seventeen distinct inputs must share at least one of sixteen outputs. SHA-256 has 2^256 possible outputs. Counting proves existence without providing a feasible way of obtaining a pair.

### A · 4.3

1. **A4.3.1** No. Support staff alone may install even an approved program. Mira should ask support.
2. **A4.3.2** The installer was quarantined at 12:04. Removal is only reported at 12:30, so at 12:15 she cannot claim deletion.
3. **A4.3.3** No. Both fixes must be running, including OS revision 42. Revision 41 fails the check even with sharing revision 8 active.
4. **A4.3.4** Rule 4 denies it. A new connection from the desk is outbound. Rule 1 covers initiation in the opposite direction and repaired rule 3 allows only the publisher as destination.

### A · 4.4

1. **A4.4.1** Row 6 creates session 64 and row 8 records the same session asking for publishing privileges. That request was denied and did not grant rights. Row 7 separately denies access to the original.
2. **A4.4.2** Row 6 confirms both checks passed, including possession of the issued token. A password leak alone leaves this unexplained.
3. **A4.4.3** The quick spread across accounts suggests spraying. We cannot infer whether one password was repeated or different pairs were tried, so stuffing and other explanations remain possible.
4. **A4.4.4** False positive for suspected intrusion, although the unusual hour was correctly detected.
5. **A4.4.5** Replace all 38. Every copied record may be subjected to offline comparisons with no service-log evidence.

### B · 4.1

1. **B4.1.1** It acts as a server while providing files to other network users.
2. **B4.1.2** A worm is suggested by spread without a user opening an infected file or taking action. That observation supports the hypothesis without proving autonomous replication.
3. **B4.1.3** A networked embedded computer, also an IoT device. A special-purpose platform may lack resources or support for installing general endpoint tools.
4. **B4.1.4** Firmware setup or boot selection is inadequately restricted. Another boot environment can bypass the normal OS sign-in and its access checks. Disk encryption could still protect data.
5. **B4.1.5** Estimate reachability and the harm if compromised. Service disruption or loss of sensitive records may be severe on the circulation server. A replaceable public calendar may suffer far less loss at the same likelihood.
6. **B4.1.6** A logic bomb. The date is the condition that triggers the destructive behavior.

### B · 4.2

1. **B4.2.1** Both results have 256 bits, 32 bytes, from SHA-256's fixed output size.
2. **B4.2.2** Equal unsalted digests expose likely password reuse. Previously computed unsalted matches can reveal common passwords directly. Unique salts remove these shortcuts while leaving individual weak passwords vulnerable.
3. **B4.2.3** Comparisons could have used a copied database offline, producing no sign-in requests or failures at the portal.
4. **B4.2.4** (a) MFA with knowledge and possession. (b) Two knowledge checks, one kind, so no MFA. (c) MFA with possession and biometrics.
5. **B4.2.5** Four failures constrain repeated online guesses against that account, including online brute force. Offline comparisons do not pass through the portal and face no such limit.
6. **B4.2.6** For independent uniform selection from typical alphabets, 26^14 is much larger than even 95^8. The extra length outweighs the smaller alphabet. Predictability or a different alphabet could change this comparison.

### B · 4.3

1. **B4.3.1** An acceptable use policy. A posted restriction is an administrative control. Enforcing it automatically would require a separate technical measure.
2. **B4.3.2** Assuming ordered first match, rule 1 admits the request before the narrower deny is reached. Move the subnet deny above the general allow.
3. **B4.3.3** Quarantine isolates the suspected file while keeping it recoverable once investigation establishes a false positive.
4. **B4.3.4** Timely patching would close that specific vulnerability once the fixed version is active, blocking infection by that path.
5. **B4.3.5** Deny outbound connections using the conventional FTP control service. Match outbound direction and destination port 21, specifying TCP if transport is a separate field. A port restriction alone cannot guarantee a ban on FTP over other ports.
6. **B4.3.6** A new or changed threat can lack a matching known signature. Current definitions still have limits.

### B · 4.4

1. **B4.4.1** A host-based indicator. An unexplained automatic service is a persistent change to the device's configuration.
2. **B4.4.2** Renaming leaves byte-identical files' digests unchanged, so the same hash can match all 40 copies while a single filename misses renamed ones.
3. **B4.4.3** Suspect spraying from the breadth of one failure per account and the burst from one source. These records cannot establish reuse of one guess. Testing different pairs could also fit.
4. **B4.4.4** The controller may lack compute capacity or agent support. A network monitor can observe its traffic externally, though internal actions may be invisible.
5. **B4.4.5** A deviation from a poorly fitted baseline can flag a legitimate weekly surge. Anomaly detection can find unfamiliar threats at the cost of false alarms. A signature detector typically lacks a known malicious pattern matching that benign workload.
6. **B4.4.6** A host monitor can still detect suspicious local changes or processes after perimeter defenses fail, enabling investigation and containment before further damage.
