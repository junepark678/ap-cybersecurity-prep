# Join the counted runtime owners to complete records in the APK database.
BEGIN {
  FS = "\t"
  while ((getline line < counts) > 0) {
    split(line, row, "\t")
    files[row[1]] = row[2]
  }
  FS = "\n"
}
function flush() {
  if (name in files) {
    if (!version || !origin || !licence || !commit || !url || !checksum || seen[name]++) {
      print "incomplete or duplicate APK metadata for " name > "/dev/stderr"
      failed = 1
    } else {
      printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n", name, version, origin, licence, commit, url, files[name], checksum
    }
  }
  name = version = origin = licence = commit = url = checksum = ""
}
/^P:/ { name = substr($0, 3) }
/^V:/ { version = substr($0, 3) }
/^o:/ { origin = substr($0, 3) }
/^L:/ { licence = substr($0, 3) }
/^c:/ { commit = substr($0, 3) }
/^U:/ { url = substr($0, 3) }
/^C:/ { checksum = substr($0, 3) }
/^$/ { flush() }
END {
  flush()
  for (name in files) {
    if (!(name in seen)) {
      print "missing APK metadata for " name > "/dev/stderr"
      failed = 1
    }
  }
  exit failed
}
