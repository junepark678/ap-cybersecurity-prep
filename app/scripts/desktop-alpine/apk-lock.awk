# Emit one complete package identity per APK database record.
function flush() {
  if (name || version || checksum) {
    if (!name || !version || !checksum || seen[name]++) {
      print "invalid APK lock record for " name > "/dev/stderr"
      exit 1
    }
    print name "=" version " " checksum
  }
  name = version = checksum = ""
}
/^C:/ { checksum = substr($0, 3) }
/^P:/ { name = substr($0, 3) }
/^V:/ { version = substr($0, 3) }
/^$/ { flush() }
END { flush() }
