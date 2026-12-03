# waggle / gossipsub v2

- Gossipsub topic stream extension: https://github.com/libp2p/specs/pull/729
- New Protocol that starts from partial messages and topic streams:
    - https://github.com/libp2p/specs/pull/732

## Orthogonal to ethp2p handshake / multistream select / and whatever the connection to the peer is: 
- This has nothing to do with ethp2p. How we form the connection with the peer or open new streams is a separate question from how the broadcast protocol should work. All it needs is some way to open streams to the remote peer. 

### Message Semantics into the application
- Push message semantics into the application. The idea that every message has a message id which is the hash of it makes things inefficient. 
        - Consider aggregations: 
            - Most aggregates received on the global aggregation topic are the same. The 16 aggregators send 2-3 distinct aggregates. But for gossipsub all these messages are different because the aggregators selection proof is different. 

### peer scoring entirely in the application

### consider removing a fixed mesh and forward to random peers

### don't need the complexity of keeping things backwards compatible and sharing the mesh with partial messages
- To avoid increasing bandwidth in the interm we can consider a way to reduce gossipsub's mesh size D. So depending on waggle peers we reduce our gossipsub mesh size. 

### Make it easy to chunk large messages to increase dissemination speed.