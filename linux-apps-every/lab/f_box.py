"""Flameshot's filled box over a made-up Wi-Fi password: `prep` opens the note, `film` records it. box.mkv from 1.5 to 9.0 s is joined to screenshot.mp4 at 23.6 s."""
import sys; sys.path.insert(0,'/tmp/lab/scripts')
from film import *
def drag(a,b,s): move(*a); time.sleep(.15); button(1,1); time.sleep(.08); move(*b,s); time.sleep(.1); button(1,0)
if sys.argv[1]=='prep':
    sh('printf "Beach house\\n\\nWi-Fi:  GullNest\\nPassword:  salty-otter-42\\n" > "/home/you/Documents/Beach house wifi.txt"')
    sh('gsettings set org.x.editor.preferences.editor use-default-font false; gsettings set org.x.editor.preferences.editor editor-font "Ubuntu 30"')
    sh('xed "/home/you/Documents/Beach house wifi.txt"',bg=True); time.sleep(5)
if sys.argv[1]=='film':
    sh('flatpak run org.flameshot.Flameshot gui',bg=True); time.sleep(4); drag((400,257),(1040,470),.7); move(900,590,.3); time.sleep(6)
    f=Film('box'); time.sleep(1.0)
    f.click('solid',[556,476,32,32],wait=.35,secs=.7); move(594,394,.4); f.drag('cover',(594,394),(848,442),.8,.3); move(900,590,.4); f.done(3); key('Escape')
