# B0 terminal log

## before

```text
$ kubectl -n haven describe pod -l app=photo-api
Name:             photo-api-576c5ffbf8-9jkzv
Namespace:        haven
Priority:         0
Service Account:  photo-api
Node:             haven-control-plane/172.18.0.2
Start Time:       Fri, 18 Dec 2026 03:20:35 +0530
Labels:           app=photo-api
                  pod-template-hash=576c5ffbf8
Annotations:      <none>
Status:           Running
IP:               10.244.0.5
IPs:
  IP:           10.244.0.5
Controlled By:  ReplicaSet/photo-api-576c5ffbf8
Containers:
  photo-api:
    Container ID:   containerd://501599684dc0b92256ace289e789d4db27f3cc7a349b4a19a1fccad190e759fc
    Image:          haven/photo-api:dev
    Image ID:       sha256:c52b8683bc2f14b448a16b744ef596acbbe66438eab912ed2fbf72b3ef825315
    Port:           8080/TCP
    Host Port:      0/TCP
    State:          Running
      Started:      Fri, 18 Dec 2026 03:20:36 +0530
    Ready:          False
    Restart Count:  0
    Liveness:       http-get http://:8080/health delay=5s timeout=1s period=5s #success=1 #failure=3
    Readiness:      http-get http://:8080/health delay=0s timeout=1s period=5s #success=1 #failure=3
    Environment:    <none>
    Mounts:
      /var/run/secrets/kubernetes.io/serviceaccount from kube-api-access-9bs7x (ro)
Conditions:
  Type                        Status
  PodReadyToStartContainers   True
  Initialized                 True
  Ready                       False
  ContainersReady             False
  PodScheduled                True
Volumes:
  kube-api-access-9bs7x:
    Type:                    Projected (a volume that contains injected data from multiple sources)
    TokenExpirationSeconds:  3607
    ConfigMapName:           kube-root-ca.crt
    ConfigMapOptional:       <nil>
    DownwardAPI:             true
QoS Class:                   BestEffort
Node-Selectors:              <none>
Tolerations:                 node.kubernetes.io/not-ready:NoExecute op=Exists for 300s
                             node.kubernetes.io/unreachable:NoExecute op=Exists for 300s
Events:
  Type     Reason     Age                From               Message
  ----     ------     ----               ----               -------
  Normal   Scheduled  43s                default-scheduler  Successfully assigned haven/photo-api-576c5ffbf8-9jkzv to haven-control-plane
  Normal   Pulled     43s                kubelet            Container image "haven/photo-api:dev" already present on machine
  Normal   Created    43s                kubelet            Created container: photo-api
  Normal   Started    42s                kubelet            Started container photo-api
  Warning  Unhealthy  23s (x3 over 33s)  kubelet            Liveness probe failed: HTTP probe failed with statuscode: 404
  Normal   Killing    23s                kubelet            Container photo-api failed liveness probe, will be restarted
  Warning  Unhealthy  3s (x11 over 41s)  kubelet            Readiness probe failed: HTTP probe failed with statuscode: 404
```

## after

```text
$ kubectl -n haven describe pod -l app=photo-api
Name:             photo-api-bbf979d99-5cqzd
Namespace:        haven
Priority:         0
Service Account:  photo-api
Node:             haven-control-plane/172.18.0.2
Start Time:       Fri, 18 Dec 2026 03:21:26 +0530
Labels:           app=photo-api
                  pod-template-hash=bbf979d99
Annotations:      <none>
Status:           Running
IP:               10.244.0.6
IPs:
  IP:           10.244.0.6
Controlled By:  ReplicaSet/photo-api-bbf979d99
Containers:
  photo-api:
    Container ID:   containerd://73ae2ff71c77f7738147a64e773e61df4ac3d5c951dbb200cc854ee692674e4d
    Image:          haven/photo-api:dev
    Image ID:       sha256:c52b8683bc2f14b448a16b744ef596acbbe66438eab912ed2fbf72b3ef825315
    Port:           8080/TCP
    Host Port:      0/TCP
    State:          Running
      Started:      Fri, 18 Dec 2026 03:21:27 +0530
    Ready:          True
    Restart Count:  0
    Liveness:       http-get http://:8080/healthz delay=5s timeout=1s period=5s #success=1 #failure=3
    Readiness:      http-get http://:8080/ready delay=0s timeout=1s period=5s #success=1 #failure=3
    Environment:    <none>
    Mounts:
      /var/run/secrets/kubernetes.io/serviceaccount from kube-api-access-bhht9 (ro)
Conditions:
  Type                        Status
  PodReadyToStartContainers   True
  Initialized                 True
  Ready                       True
  ContainersReady             True
  PodScheduled                True
Volumes:
  kube-api-access-bhht9:
    Type:                    Projected (a volume that contains injected data from multiple sources)
    TokenExpirationSeconds:  3607
    ConfigMapName:           kube-root-ca.crt
    ConfigMapOptional:       <nil>
    DownwardAPI:             true
QoS Class:                   BestEffort
Node-Selectors:              <none>
Tolerations:                 node.kubernetes.io/not-ready:NoExecute op=Exists for 300s
                             node.kubernetes.io/unreachable:NoExecute op=Exists for 300s
Events:
  Type    Reason     Age   From               Message
  ----    ------     ----  ----               -------
  Normal  Scheduled  41s   default-scheduler  Successfully assigned haven/photo-api-bbf979d99-5cqzd to haven-control-plane
  Normal  Pulled     41s   kubelet            Container image "haven/photo-api:dev" already present on machine
  Normal  Created    41s   kubelet            Created container: photo-api
  Normal  Started    40s   kubelet            Started container photo-api
```

## Service verification

```text
$ kubectl -n haven get pods
NAME                        READY   STATUS    RESTARTS   AGE
photo-api-bbf979d99-5cqzd   1/1     Running   0          41s
$ ./scripts/verify_b0.sh | tail -2
{"service": "photo-api", "config": {"max_upload_mb": "25", "region": "us-east-1"}}
B0 OK (restarts: 0)
```
