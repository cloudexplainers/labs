from Xlib import display,X,protocol
d=display.Display(':10'); r=d.screen().root; a=d.intern_atom
w=d.create_resource_object('window',r.get_full_property(a('_NET_CLIENT_LIST'),X.AnyPropertyType).value[0]); print(w.get_wm_name())
r.send_event(protocol.event.ClientMessage(window=w,client_type=a('_NET_WM_STATE'),data=(32,[1,a('_NET_WM_STATE_FULLSCREEN'),0,1,0])),event_mask=X.SubstructureRedirectMask|X.SubstructureNotifyMask); d.sync()
