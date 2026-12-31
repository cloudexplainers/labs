# Commands from the Proxmox tutorial

Everything else in the video is clicked in the Proxmox web page. Replace `SERVER` with your own server's address.
Tested on Proxmox VE 9.3 with Linux Mint 27, Debian 13 and Jellyfin 12.4 in December 2026.

## Open Proxmox

`https://SERVER:8006` in a browser on your normal computer. Sign in as `root`.

## Jellyfin, inside the movies container (101)

```bash
apt update && apt install -y curl
curl -s https://repo.jellyfin.org/install-debuntu.sh | bash
```

## Copy a film in

On your own computer:

```bash
scp my-film.mkv root@SERVER:/root/
```

Then in the server's shell:

```bash
pct exec 101 -- mkdir -p "/movies/My Film (2010)"
pct push 101 /root/my-film.mkv "/movies/My Film (2010)/my-film.mkv"
```

## Ten containers from one template

Template 200 is a small Debian container turned into a template (right-click it, Convert to template). In the server's shell:

```bash
for i in {1..10}; do pct clone 200 $((200+i)) --hostname test-$i; pct start $((200+i)); done
```

And to remove them again. This deletes containers 201 to 210, so check that they are the test ones:

```bash
for i in {1..10}; do pct destroy $((200+i)) --force; done
```

## Attach the backup drive to a new Proxmox, without formatting it

Look up the drive's name under Disks first. Ours was `/dev/sdb1`.

```bash
mkdir -p /mnt/pve/backup-drive
mount /dev/sdb1 /mnt/pve/backup-drive
ls /mnt/pve/backup-drive/dump
echo "UUID=$(blkid -s UUID -o value /dev/sdb1) /mnt/pve/backup-drive ext4 defaults,nofail 0 2" >> /etc/fstab
```

Then in the web page: Datacenter, Storage, Add, Directory. ID `backup-drive`, Directory `/mnt/pve/backup-drive`, and under Content tick Backup and untick Disk image.
Restore from backup-drive, Backups. The new server suggests number 100, so type the old number.

## The command that destroys a computer

ONLY inside a virtual machine you can throw away, after taking a snapshot of it:

```bash
sudo rm -rf / --no-preserve-root
```
