# Updating him on your phone

1. Save the `taylor-update-….zip` I send you to your phone's Download folder.
2. **The first time only**, in Termux, run this one line, using the zip's own name:
   `cd ~/taylor-live && unzip -o -j /sdcard/Download/taylor-update-20261211-1.zip taylor-update/update.sh && sh update.sh`
3. **Every time after**, run: `sh ~/taylor-live/update.sh`. It picks the newest update in Download by itself.
4. You don't need to stop him first. The updater stops him, saves the old version, puts the new one in, starts him and
   checks him. His memories, people, day 0, diary, settings and switches are never touched.
5. When it says "Done", open Chrome and pull down to reload. If it asks, tap Accept once for his updated file.
6. If something fails, it puts the old version back by itself and tells you so.
7. If he seems wrong after an update, run `sh ~/taylor-live/update.sh --rollback` to go back to the version before.
8. A reply you send from a notification during the minute he's stopped may not reach him. Send it again after.
