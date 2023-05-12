#!/usr/bin/bash
# mail.sh
# Mail a video link

mail_link(){
video_link=$1
subject=$2
mail=$3

if [[ -n ${subject} && -n ${mail} ]];
then
    echo "${video_link}" | neomutt -s "${subject}" "${mail}"
else
    echo "Missing arguments"
    exit 1
fi
}
mail_link "$@"
