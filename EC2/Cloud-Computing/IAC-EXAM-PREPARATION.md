# IaC Exam Preparation — Explain Supplied Infrastructure Code

**BITS M.Tech Cloud Computing · Standalone study companion · Instructor source ZIP verified**

**Context:** Professor Arun Vadekkedhil said on November 15 that numerical/scenario questions are expected, while writing full IaC/scripts from scratch is being avoided. Earlier he emphasized understanding supplied scripts. Therefore this document is **interpretation practice**, not a prediction that code-reading will definitely appear.

Study alongside [Chapter 9](CHAPTER-09.md), [Chapter 10](CHAPTER-10.md), and [Chapter 11](CHAPTER-11.md). All examples use the uploaded VM_Prov_Scripts.zip (8 actual files). The code has been inspected, **not executed**.

## 1. Read any IaC question in six passes

1. **Tool:** AWS CloudFormation, Kubernetes, Bash wrapper, or another system? YAML alone doesn't establish which.
2. **Inputs:** What parameters/defaults/allowed values are supplied and overridden?
3. **Resources:** Which objects are created, and which references connect them?
4. **Runtime:** What happens when the VM boots, container starts, or change is applied?
5. **Changes/failure:** Does an update replace or restart a resource? Can quotas, permissions or placement prevent it?
6. **Evidence and cleanup:** What do outputs/events show? What remains billable?

**Exam response structure:** State the **given**, identify the **resources**, trace the **execution**, show any **arithmetic**, and mention a **limitation**. Never call an unsupported state "guaranteed."

## 2. The actual CloudFormation template: demo2c_template.yaml

The instructor template has top-level sections: **AWSTemplateFormatVersion, Description, Parameters, Resources, Outputs**. It declares **one EC2 instance** and **one security group**; it does NOT declare a load balancer, database or Kubernetes Pod.

### 2.1 Parameters

| Parameter | Source definition | Meaning |
|---|---|---|
| InstanceType | String, default **t3a.micro**, allowed **t3a.nano/micro/small/medium** | Selects EC2 size; other values fail template validation |
| AmiId | Required **AWS::EC2::Image::Id**, no default | Must be supplied when stack is created |
| Owner | String, default **student** | Resource tag |
| Project | String, default **zg527-session11** | Naming and tagging |
| Env | String, default **demo**, allowed demo/dev/prod | Tag and input validation |

**Question: What if AmiId is omitted?** The template cannot provision without that required parameter. The companion Bash script looks up a matching Ubuntu 24.04 AMI dynamically and supplies its ID.

**Question: What if InstanceType=t3a.large?** Rejected, because the value is not in AllowedValues. **Important:** Even an allowed type can be denied by AWS account IAM/SCP or quota/capacity limits.

### 2.2 Resources: WebSecurityGroup

Actual source excerpt:

~~~yaml
WebSecurityGroup:
  Type: AWS::EC2::SecurityGroup
  Properties:
    GroupDescription: HTTP from anywhere (demo only)
    SecurityGroupIngress:
      - IpProtocol: tcp
        FromPort: 80
        ToPort: 80
        CidrIp: 0.0.0.0/0
~~~

**Meaning:** A security group permits inbound **TCP port 80 from all IPv4 sources**. It does **not** explicitly permit SSH port 22 or HTTPS port 443. For public reachability, the VM still needs appropriate IP/routing and a working nginx service. This is for a lab, not a production secure baseline.

### 2.3 Resources: WebServer

Actual source excerpt:

~~~yaml
WebServer:
  Type: AWS::EC2::Instance
  Properties:
    ImageId: !Ref AmiId
    InstanceType: !Ref InstanceType
    SecurityGroupIds: [!GetAtt WebSecurityGroup.GroupId]
~~~

**!Ref AmiId:** substitute supplied AMI ID. **!Ref InstanceType:** substitute VM type. **!GetAtt WebSecurityGroup.GroupId:** obtain created group's ID. A resource reference also lets CloudFormation infer a deployment dependency.

### 2.4 Guest user-data, not AWS running Linux on the host

Source body:

~~~yaml
UserData:
  Fn::Base64: !Sub |
    #!/bin/bash
    apt-get update -y
    apt-get install -y nginx
    echo "<h1>ZG527 - built from CloudFormation</h1><p>type: ${InstanceType}</p>" > /var/www/html/index.html
    systemctl enable --now nginx
~~~

**Fn::Base64** encodes the text for EC2 user-data; it is **not encryption**. **!Sub** substitutes InstanceType into the script. On a suitable Ubuntu AMI, **cloud-init inside the new VM** runs user-data, refreshes package metadata, installs nginx, writes the HTML page and enables/starts nginx.

**Exam trap:** A stack update changing InstanceType does **not** guarantee user-data is run again. On a stop/start without replacement, the previously written HTML can still show the old type. The file is static, like the Golden AMI hostname example in Chapter 9.

**Security trap:** Do not put production passwords or long-lived tokens in user-data; Base64 provides no secrecy.

### 2.5 Outputs

The instructor declares **InstanceId = !Ref WebServer** and **PublicIp = !GetAtt WebServer.PublicIp**. Outputs **report attributes**, they do not create extra machines. Public IP availability depends on the deployment's network.

## 3. What the companion script demo2c_cfn.sh does

The Bash wrapper sets **AWS_DEFAULT_REGION=ap-south-1**, uses stack **zg527-demo2c** and searches current Ubuntu 24.04 images published by Canonical owner **099720109477**.

| Actual command | Effect | Exam warning |
|---|---|---|
| ./demo2c_cfn.sh create | Validate template, create stack with t3a.micro, wait, display outputs and events | Stack creation isn't proof nginx returns HTTP 200 |
| ./demo2c_cfn.sh changeset | Prepare/inspect t3a.micro → t3a.small proposed update | Does **not** apply change |
| ./demo2c_cfn.sh execute | Execute change set, wait for update, show instance type | May interrupt guest operation |
| ./demo2c_cfn.sh drift | Manually change EC2 Owner tag, then detect/describe drift | **Detection doesn't repair it** |
| ./demo2c_cfn.sh delete | Delete managed stack, wait for completion | Does not clean arbitrary unrelated AWS resources |

**Change-set interpretation:** The script displays **Replacement** property of the EC2 ResourceChange. **False** means resource is updated in place (can still require stop/start), while **True** indicates replacement. Never assume uninterrupted service just because Replacement=False.

**Drift explained:** The script runs **aws ec2 create-tags** on the instance, assigning **Owner=someone-else-edited-in-console**. Now the real resource differs from the stack's expected Owner. Detect-stack-drift identifies reported differences; returning to expected configuration requires an explicit corrective action.

## 4. Six realistic exam questions with full answers

**Q1. (2 marks) List everything the YAML creates.**

**Answer:** One AWS::EC2::Instance and one AWS::EC2::SecurityGroup, plus nginx installed inside the guest at first boot. It doesn't create a database, S3 bucket, load balancer, Kubernetes cluster or public DNS.

**Q2. (3 marks) Why is port 80 reachable but SSH is not explicitly allowed?**

**Answer:** SecurityGroupIngress permits only TCP 80 from 0.0.0.0/0; no TCP 22 rule is declared. Application and internet reachability still require network routing, correct IP and web server readiness.

**Q3. (4 marks) Change set says Replacement=False. Is there zero downtime? Will the page show t3a.small?**

**Answer:** **No.** The EC2 type change can involve a stop/start interruption even without replacement. On a surviving instance, ordinary first-boot user-data won't automatically regenerate static page text. Page could continue to show t3a.micro. Read actual change-set details and test application readiness.

**Q4. (4 marks) CloudFormation stack is CREATE_COMPLETE, but HTTP requests fail. Why?**

**Answer:** Resource creation and application readiness differ. Check assigned public IP, VPC/subnet routing, security group/NACL, nginx process, cloud-init logs, package install output and correct URL. CREATE_COMPLETE does not guarantee end-to-end business service.

**Q5. (5 marks) Someone edits the Owner tag manually. What is drift and what happens when the drift command runs?**

**Answer:** Expected Owner from the template/parameter no longer matches actual Owner. The instructor's command performs detection and reports a changed resource/property; it does **not** automatically restore Owner. Repair the tag using a controlled stack update/reconciliation procedure and confirm result.

**Q6. (5 marks) A valid IaC file requests a supported instance but deployment fails. Why?**

**Answer:** Valid YAML and allowed parameter values are necessary but insufficient. Actual AWS permission/IAM/SCP, vCPU quota, AZ capacity, AMI availability, network/VPC configuration, resource creation permissions and guest bootstrap may fail at different stages. State the failing stage and evidence before suggesting a remedy.

## 5. Interpret other actual instructor scripts (not all demonstrated on November 15)

### 5.1 Lab 1: demo1_image_provisioning.sh

- **step1** launches Ubuntu with nginx bootstrap/user-data and waits for HTTP 200.
- **step2** uses **aws ec2 create-image --no-reboot** (the ZIP has NO automatic snapshot/register-image fallback) then waits for AMI.
- **step3** launches B from saved AMI without fresh user-data.
- **compare** shows timings; **cleanup** removes created infrastructure.
- **all** executes through compare but **does not perform cleanup automatically**.

**Scenario:** Why does B display A's hostname? Because A expanded hostname before writing a static HTML file; B received that file on copied disk. AMI/snapshot does not copy running RAM.

### 5.2 QEMU Lab 2A: demo2a_launch_hosts.sh

Creates **two** EC2 hosts A/B and bootstraps QEMU guest scripts. A1 starts source, A2 triggers QMP migration, B receives. **Three terminals ≠ three EC2 hosts.** It uses **512 MiB guest RAM**, default bandwidth cap **20 MiB/s**, deadline **150 seconds** and configured downtime target **300 ms**.

**Question:** Does DIRTY=150 guarantee a 150 MiB/s dirtying rate? **No.** It selects a busy repeated guest-memory-writing workload; actual dirtying depends on execution performance and must be measured.

### 5.3 Future manual Lab 2B: demo2b_cold_storage.sh

The **run** action launches **t3a.micro**; creates separate **8-GiB gp2 volume**, attaches it, then modifies volume **to gp3 with 4,000 IOPS** while EC2 stays running. Subsequently it **stops the EC2**, changes type to **t3a.small**, and restarts.

**Question:** Which part is live storage modification versus cold compute resize? **Answer:** gp2→gp3 while running is storage change; stop/type-change/start is cold resize. It is **not** proof of moving guest RAM across AWS physical hosts.

### 5.4 Future manual Lab 3: demo3_capacity.sh

- **quotas:** reads Running On-Demand EC2 vCPU quota.
- **reserve:** targeted **1 × t3a.nano On-Demand Capacity Reservation** in an AZ, with planned 30-minute expiration. The reservation can incur cost while idle.
- **launch:** starts matching instance into that reservation.
- **release:** terminates instance and cancels reservation.
- **simulate:** calls **lease_scheduler.py**.

**Source completeness issue:** The supplied 8-file ZIP **does not contain lease_scheduler.py**, so the simulate action **cannot be reproduced from this ZIP alone**. Do not invent its allocation algorithm or outputs.

### 5.5 Future manual Lab 4: demo4_k8s_scheduling.sh

- **prep** deploys metrics-server, including an **insecure kubelet TLS workaround for classroom use only**.
- **requests** creates Deployment **web** with **2 nginx replicas**, each CPU request **500m**, memory request **128Mi**, CPU limit **1**, memory limit **256Mi**. It scales to **10 replicas** and inspects Pending pods, then reduces requests to **100m CPU / 64Mi** to illustrate scheduling.
- **qos** demonstrates QoS and memory-limit/OOM behaviour; **hpa** autoscaling; **resize** in-place resource resizing on supported versions; **rightsize** usage review; **cleanup** removes resources.

**Scenario:** Why can Pods remain Pending when actual CPU looks low? Because scheduler uses **declared requests and node allocatable CPU/memory**, not just current CPU usage. Reducing requests without measurement can cause contention; don't automatically copy the demonstration values into production.

## 6. Syntax dictionary (for quick lookup in an open-book exam)

| Syntax | Meaning |
|---|---|
| !Ref X | Value of X parameter or identifier of a resource (depending on type) |
| !GetAtt A.B | Retrieve attribute B from resource A |
| !Sub | Substitute expressions in template text |
| Fn::Base64 | Encode user-data, NOT encrypt |
| AllowedValues | Parameter values permitted by template |
| AWS::EC2::Instance | CloudFormation EC2 instance |
| AWS::EC2::SecurityGroup | Security-group resource |
| 0.0.0.0/0 | Every IPv4 address for that traffic rule |
| create-change-set | Preview proposed changes |
| execute-change-set | Apply changes |
| detect-stack-drift | Compare managed resource state to expected properties |
| replicas | Desired Pod copies |
| requests.cpu: 500m | Half a CPU reserved for scheduling |
| limits.memory: 256Mi | Container memory ceiling; exceed can OOMKill |

## 7. One-page revision checklist

For every snippet: **tool → input parameters/defaults → resources → references/dependencies → networking → boot/runtime setup → desired state → failures/changes → outputs → cleanup/cost/security**.

**Extra numerical practice:** Kubernetes worker pool has **3 CPUs allocatable**, 10 pending replicas each request **500m**. Ignoring all other pods and constraints, **floor(3000m / 500m) = 6** fit, so **4 remain Pending**. This is a simplified practice question, not the output of the instructor's actual cluster.

**Source boundaries:** Code is read from the actual uploaded ZIP, **not executed**. The November 15 professor's statement discourages writing IaC scripts from scratch; it does not promise that interpreting an IaC excerpt will be an exam question. Follow official exam materials and binding rules.

[Cloud Computing Master Index](README.md)
