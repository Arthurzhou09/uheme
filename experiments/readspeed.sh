# https://handyman.dulare.com/a-quick-way-to-check-sd-card-speed-in-linux-command-line/

# read (100 Mb, 10 times): 1.4 GB/s
# write (100 Mb, 10 times): 35.8 MB/s

# write
sync && dd if=/dev/zero of=~/testfile bs=100M count=10 oflag=dsync && sync

# read
sync && dd if=~/testfile of=/dev/null bs=100M count=10 iflag=dsync && sync

rm ~/testfile
