# Addressing table (T-46)

Lab network `192.168.20.0/24`, host-only, DHCP off. Taken from Ali's laptop (the deployment host).

| Machine | Hostname | Lab adapter | Lab IP | MAC of lab adapter | NAT adapter | Default gateway |
|---|---|---|---|---|---|---|
| Host laptop | (own) | `vboxnet0` | `192.168.20.1/24` | `0a:00:27:00:00:00` | none | home Wi-Fi router |
| VM1 | `bscs25020-web` | `enp0s8` | `192.168.20.10/24` | `08:00:27:c7:ed:33` | `enp0s3`, `10.0.2.15` | `10.0.2.2` (NAT) |
| VM2 | `bscs25020-api` | `enp0s8` | `192.168.20.20/24` | `08:00:27:c3:a7:dc` | `enp0s3`, `10.0.2.15` | `10.0.2.2` (NAT) |

The lab adapter has no gateway. Both VMs show `10.0.2.15` because each VM has its own private NAT.
