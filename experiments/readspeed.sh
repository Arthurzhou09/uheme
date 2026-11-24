# https://handyman.dulare.com/a-quick-way-to-check-sd-card-speed-in-linux-command-line/

# write
sync && dd if=/dev/zero of=~/testfile bs=100M count=10 oflag=dsync && sync

# read
sync && dd if=~/testfile of=/dev/null bs=100M count=10 iflag=dsync && sync

rm ~/testfile
