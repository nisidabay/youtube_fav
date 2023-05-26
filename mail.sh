#!/usr/bin/bash
# mail.sh
# Mail a video link

# This script sends an email using the `neomutt` command-line email client.
# The email contains a YouTube video link as its body and is sent to the provided email address
# with the provided subject line. If either the subject or email address is not provided,
# the script prints an error message and exits with status code 1.
#
# Usage:
# bash mail.sh <video_link> <subject> <email_address>
#
# Args:
# <video_link> - The YouTube link of the video to be sent in the email body.
# <subject> - The subject line of the email.
# <email_address> - The email address to send the email to.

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
