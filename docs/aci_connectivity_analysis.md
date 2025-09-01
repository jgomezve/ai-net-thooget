# ACI Troubleshooting

## External Connecitivity

### ACI Forwarding

A Subnet defined in a ACI Fabric can be advertised out of the Border Leafs using a Routing protocols (Static, OSPF, BGP) by using any of the following methods

* Route Maps: Route-Map attached to the L3Out matching IP Addresses created inside a Bridge Domain (BD)
* Bridge Domain to L3OUT assignment: A BD can be explicititely associate with an L3OUT

For any of the two alternatives shown above it is imperative tha the subnets configured under the BD are set as public (Advertised Externally)
