# Shared JDK lookup for the installer and the live simulation.
jdk=${CAMPO_JDK:-${JAVA_HOME:-}}
studio="/Applications/Android Studio.app/Contents/jbr/Contents/Home"
if [[ -z "$jdk" && -x "$studio/bin/javac" ]]; then jdk="$studio"; fi
if [[ -n "$jdk" ]]; then
    export PATH="$jdk/bin:$PATH"
fi
