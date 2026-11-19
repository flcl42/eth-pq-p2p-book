# rerun validation if node publishes a previously seen message

URL: https://github.com/libp2p/go-libp2p-pubsub/pull/719
State: closed
Author: sukunrt
Created: 2026-07-02T08:45:37Z
Closed: 2026-07-06T07:35:14Z
PR merged: 2026-07-06T07:35:14Z

## Body

This allows the node to publish messages that were previously ignored/rejected for whatever reason. Forwarding only happens once. 

This is a problem in ethereum when a node sees a block very early and attests immediately. If the node pushed the attestation as fanout, it'd mean that the fanout peers if they've not seen the block with park the message for later processing(ValidationIgnore). But now when they later do see the block and process the attestation, they won't forward the attestation to the mesh again. See test `TestGossipsubForwardAfterIgnore`

This will always rerun validation on locally published messages which don't pass validation. I think this is okay as it's strictly for locally published messages and not network received messages. 

@Wondertan does this change break anything for you? 

## Comments

### Wondertan 2026-07-02T09:45:36Z

Presumably it shouldn't break Celestia's DA network, but still better be tested. However, I am not part of the team anymore, so cc @vgonkivs 

### vgonkivs 2026-07-02T10:14:06Z

Thanks @Wondertan. Tbh I don't see how this PR breaks our nodes.
