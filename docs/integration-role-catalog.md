# Integration Role Catalog

This page documents the primary-role grouping used by `farmctl integrations`. These categories describe where each integration is most useful in a compute farm; they do not imply that a tool is installed, configured, or suitable for every environment. Each integration has one primary section for predictable selector navigation, even though some tools support additional roles. For example, Slurm can schedule both CPU and GPU workloads, and Kubernetes can orchestrate workloads that consume either resource type.

## Compute pools and workload scheduling

**Best fit:** scheduling and distributing work across farm nodes, especially CPU/HPC jobs. Slurm (`slurm`) is an HPC scheduler for CPU and GPU resources; Ray (`ray`) distributes CPU- and GPU-backed tasks; Nomad (`nomad`) schedules containerized and batch workloads; BOINC (`boinc`) coordinates distributed task execution across participating nodes; and Son of Grid Engine (`son-of-grid-engine`) provides queue-based batch scheduling.

## GPU and AI compute

**Best fit:** distributed model training/inference and accelerator-specific AI performance. DeepSpeed (`deepspeed`) provides distributed deep-learning optimizations, while IPEX-LLM (`ipex-llm`) accelerates supported LLM workloads on Intel CPUs, GPUs, and NPUs. These are workload frameworks/runtimes, not general-purpose node schedulers.

## Cluster orchestration and workflow control

**Best fit:** deploying, scaling, reconciling, or coordinating cluster workloads and services. Kubernetes (`kubernetes`) orchestrates containers and schedules workloads; KEDA (`keda`) scales Kubernetes workloads from events; Argo CD (`argocd`) reconciles Git-managed applications; Temporal (`temporal`) coordinates durable application workflows; and Rubix (`rubix`) is grouped with cluster operations. Rubix can refer to different products, so confirm the intended adapter.

## Provisioning and configuration management

**Best fit:** preparing infrastructure and configuring hosts before they join or run workloads in the farm. Ansible (`ansible`) automates host configuration, while Terraform (`terraform`) declaratively provisions infrastructure resources.

## Storage and file movement

**Best fit:** shared storage capacity, dataset placement, backup, and synchronization. TrueNAS (`truenas`) provides network-attached/pool storage; rsync (`rsync`) synchronizes files between systems; and rclone (`rclone`) transfers and synchronizes files across local and cloud backends. The latter two move data but do not themselves provide a shared filesystem or storage pool.

## Messaging, queues, and streaming data

**Best fit:** distributing job messages, events, and telemetry between workers and services. NATS JetStream (`nats-jetstream`), Kafka (`kafka`), ZeroMQ (`zeromq`), RabbitMQ (`rabbitmq`), Redpanda (`redpanda`), Redis Streams (`redisstream`), and MQTT (`mqtt`) provide messaging, queue, or streaming functions. Durable streams may persist messages, but they are not general-purpose disk pools.

## Networking and service connectivity

**Best fit:** connecting nodes, controlling traffic, routing requests, and exposing endpoints. Cilium (`cilium`) provides Kubernetes networking and policy; Tailscale (`tailscale`) and WireGuard (`wireguard`) connect nodes securely; NGINX (`nginx`) proxies and load-balances services; ngrok (`ngrok`) tunnels to node services; Cloudflare (`cloudflare`) supports DNS and edge networking; and IXP (`ixp`) is intended for exchange/peering connectivity. Verify the specific IXP adapter target.

## Node inventory and IP registries

**Best fit:** documenting hardware/network inventory and address ownership, not scheduling jobs. NetBox (`netbox`) provides infrastructure inventory and IP address management; ARIN (`arin`) and RIPE (`ripe`) provide Internet number-resource registry and related network data.

## Monitoring, metrics, logs, and traces

**Best fit:** observing node and workload health and investigating distributed requests. Prometheus (`prometheus`) and VictoriaMetrics (`victoriametrics`) collect/store time-series metrics; Grafana (`grafana`) visualizes operational data; Loki (`loki`) aggregates logs; and Tempo (`tempo`) stores and queries distributed traces.

## Security and runtime protection

**Best fit:** detecting suspicious activity or enforcing runtime controls on nodes and workloads. Falco (`falco`) detects runtime behavior; Tetragon (`tetragon`) provides eBPF-based process and Kubernetes security visibility/enforcement; and Falcon (`falcon`) is categorized as endpoint protection based on the current `falconctl` probe. Confirm the intended Falcon product and adapter.

## Cloud and bare-metal providers

**Best fit:** sourcing additional virtual or physical compute capacity. Hetzner (`hetzner`) and OVH (`ovh`) supply cloud or dedicated-server resources; Equinix Metal (`equinix-metal`) supplies on-demand bare-metal servers and associated networking.

## Databases, analytics, and APIs

**Best fit:** querying, analyzing, or exposing inventory and operational data; these integrations do not create CPU/GPU pools. SQL (`sql`) represents relational database clients; DuckDB (`duckdb`) is an embedded analytical database; GraphQL (`graphql`) is an API query interface; and Apollo (`apollo`) is grouped as API/GraphQL tooling. Apollo can refer to different products, so confirm the intended adapter.

## Industrial and device I/O

**Best fit:** exchanging telemetry or control data with facility, building, and physical devices. NubeIO (`nubeio`) integrates industrial/building and IoT devices; Modbus (`modbus`) communicates with industrial equipment; and BACnet (`bacnet`) connects building-automation systems.

## General utility

**Best fit:** support work rather than a farm control plane or resource pool. Regex (`regex`) provides pattern matching and text extraction/filtering.

## Selector implementation and maintenance

The category-to-component mapping is `INTEGRATION_GROUPS` in `src/farmctl/integration_menu.py`. The selector builds its displayed rows and keyboard traversal order from that mapping. Category headings are display-only: they do not change component identifiers, saved enablement, availability probes, or per-run overrides. `COMPONENTS` in `src/farmctl/integration_inventory.py` remains the canonical catalog for configuration and CLI validation.

When adding or removing an integration, update the canonical component catalog, local availability probes, exactly one primary-role group, and the appropriate user-facing documentation. The test `test_primary_role_groups_cover_each_component_exactly_once` checks that every catalog entry appears once and only once. Keep descriptions practical, and do not imply that a component directly provides pooled CPU, GPU, or disk capacity when it instead schedules work, moves files, or reports telemetry.
