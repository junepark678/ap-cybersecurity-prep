/**
 * The file that registers `value`, byte for byte as the compiler writes it: compact JSON with characters left unescaped.
 * The index holds the hash of that whole file and a page cannot read a script's bytes, so the loader writes them again
 * from what registered. The build refuses a bank whose files are not in this form. No imports: the build scripts load
 * this file in Node.
 */
export const trainerScript = (key: string, value: unknown): string =>
  `(function(r){r[${JSON.stringify(key)}]=${JSON.stringify(value)};})(self.APCY_DATA=self.APCY_DATA||{});\n`;
