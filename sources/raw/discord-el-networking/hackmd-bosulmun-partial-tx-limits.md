# Mitigations for Sparse Blobpool Attack

## On the Bosul Attack

(todo: link)
> This document was originally written in Korean and translated into English with the help of AI.

### Impact

In short, the attack works as follows: the attacker signals false availability and manages to place a partial blob transaction (hereafter referred to as a *false partial blob*) into the victim’s blobpool (step 1), and then sends sequential nonce transactions (step 2). The impact on the two roles of the blobpool is as follows.

1. **From the block-building perspective**

- It remains safe as long as the block builder constructs blocks using **full blob transactions that are sequential with the on-chain nonce**.
- It becomes risky if partial blobs are also considered when building blocks.
  - Risk profiling for this scenario is required.
  - Builders may choose a higher value of *k* than the minimum.

2. **From the pre-propagation perspective**

- The victim’s `GetBlobs` success rate decreases.
- However, the impact is limited because  
  (1) propagation from the CL can still be relied upon, and  
  (2) large-scale attacks are expensive.

### Mitigations

#### Detecting malicious peers

The initial solutions considered focused on detecting malicious peers. In the current system, the victim cannot distinguish the attacker in either step 1 or step 2 for the following reasons.

1) **Step 1. There is no penalty for attackers who do not respond to transaction requests**

- A peer scoring mechanism could be introduced to make such attacks more difficult.
- Possible reasons why such a mechanism has not existed so far include:
  - The peer may be temporarily busy or may have evicted the transaction.
  - If peers below a certain score were disconnected:
    - Attackers could manipulate their score by sending valid transaction data along with malicious behavior.
    - This could favor peers with more resources, raising concerns about clustering.

2) **Step 2. The attack works regardless of how nonce transactions after the false partial blob are fetched**

- Random fetch does not help.
  - The attacker can respond with partial blobs to partial blob requests and full blobs to full blob requests.
- The execution of subsequent transactions is blocked by the false partial blob transaction, and since this transaction is not globally available, the blockage will not be resolved.
- Requesting random cells also does not help.
  - The attack uses transactions generated locally by the attacker, where only the attacker knows the full data.

#### Detecting false partial blob transactions

Later discussions explored detecting false partial blobs.

- **Availability Signal**
  - Each peer broadcasts which cells it possesses after inserting a blob transaction into the blobpool.
  - Based on these messages, a world view is constructed describing which peers have which cells.
  - The system must periodically check whether peers still have those cells and update the world view accordingly.
    - Transactions may be categorized into stages depending on how long they have been in the blobpool.

This approach increases the cost of the attack because it allows the system to determine more reliably which parts of a transaction are available from which peers. Such information may also help future mempool designs. For example, transactions could be fetched only when needed rather than eagerly, or used to guarantee global availability (speculative, we have something similar, knownTxs)

However, this approach **weakens the overall mempool security assumptions**. As explained in the **Marios attack**, maintaining a secure mempool would now require assuming an honest majority of peers. My view on this is as follows.

- Below we discuss approaches that apply local mempool policies without relying on peer responses.
- The impact of basic attack (the bosul attack) should be reevaluated like above.
- This cannot be avoided regardless of which mempool sharding approach is chosen.
  - Ultimately, safe block building must be possible even on top of partial blobs, and this would require global availability, implying an honest-majority assumption. This part is somewhat speculative.

#### Limiting the impact of the attack

More recently, discussions have shifted toward accepting the possibility of false partial blobs and limiting their impact through local mempool policies.

- **Modulate fetch probability according to nonce**
  - Always perform full fetches for relatively new accounts.
  - This increases the cost of the attack.
  - However, attackers might acquire accounts with high nonces or artificially increase nonce values using cheap transactions.

- **Limit the number of transactions an account can accumulate if its lowest-nonce transaction is a partial blob**
  - Such accounts can accumulate at most [TBD] transactions.
  	- Blobpool is not currently utilizing the full limit of 16 transactions per account. In practice, accounts have the following distribution of transactions per account. (Sample size: 298, based on a mainnet environment with Geth) 
  	- ![Screenshot 2026-03-16 at 4.37.53 PM](https://hackmd.io/_uploads/Sk7DQVH5Wg.png)
  	- If we set the transaction count limit to half of the current limit, i.e., 8, around 90% of honest accounts would see no change in the number of transactions stored from a local perspective, regardless they have a partial blob transaction for their lowest nonce.
  - To evaluate the behavior for the remaining ~10% of accounts, I ran an experiment. First, transactions entering the blobpool were tagged as F(Full) with a prob. of 15%, and P(partial) with a prob. of 85%.
  - Accounts were labeled based on their lowest-nonce transaction:
	- **F account:** lowest-nonce transaction is F
	- **P account:** lowest-nonce transaction is P
  - As the chain progressed, I observed accounts that transitioned from **P → F**, and measured **how many peers knew the transactions for those accounts**.
  - ![telegram-cloud-photo-size-5-6176801917212757614-w](https://hackmd.io/_uploads/SJR0gHHq-l.jpg)
  - As mentioned earlier, the number of accounts that accumulate more than 8 transactions is small, so the sample size (denoted as *n*) is limited. Nevertheless, across all nonce offset ranges, at least 9 peers are aware of the corresponding transactions. (when p=0.15, 1.35>1 peers)
  	- Another interesting observation is that the number of peers aware of a transaction decreases as the nonce offset increases, and then rises again. This can be interpreted as follows:
	- **Offset 7–9 drop**  
		- Transactions in this range are relatively fresh transactions that entered the pool within a short time window. In these cases, the P→F transition occurs before full propagation has taken place.
	- **Offset 10–15 rebound**  
		- High nonce offest indicates that the account has accumulated many older transactions. Older transactions tend to have already propagated sufficiently across peers.
  - Additionally, transactions from these accounts are limited to 50% of the entire blobpool.
  	- In this case, eviction occurs separately for the two types of accounts.
  	- Limiting the number of transactions per account restricts how many transactions an attacker can accumulate. However, an attacker may repeatedly try until their transactions are classified as belonging to an **F account**. Therefore, it is also important to control the proportion of transactions coming from **P accounts** in the overall blobpool.
  		- Suppose that the number of transactions triggered by each account is normalized. In other words, the probability that an active account is classified as P or F follows the same ratio as newly arriving transactions: **85:15**.
  		- Under this assumption:
		- **Maximum transactions from P accounts** = 0.85n × 8 = **6.8n**
		- **Maximum transactions from F accounts** = 0.15n × 16 = **2.4n**
		- This gives:
		- **Share of transactions from P accounts** = 6.8 / 9.2 ≈ **73.9%**
		- From this simple calculation, we can cap the transactions from **P accounts** at **75%** without affecting user experience.
		- However, in practice, the number of transactions triggered by each account is unlikely to be normalized, and further analysis would be required.

---

## On Async Blobs

This document is not meant to support or reject async blobs. It is important to consider the similar proposal, async blobs, whose initial design was recently introduced alongside blob streaming EIP. This design includes two major components: the **ticket mechanism** and **CL-based propagation**.

The biggest advantage of CL propagation is **scalability**. Sparse blobpool requires a certain proportion of providers to ensure propagation reliability. In contrast, async blobs use CL subnets, and nodes other than builders do not need to possess the full blobs for any transaction.

This also aligns with the current purpose of blobs. Clients primarily need blobs for **availability checks**, and these checks occur on the CL. Therefore, moving blobs to the CL may appear natural. Although this introduces additional EL–CL communication, it should also be noted that the EL currently transmits larger blob data through `getBlobs`.

The advantage of the ticket mechanism is that it eliminates concerns about the previously described attack. However, depending on how effective our mitigation strategies are, this advantage may not be significant. Another advantage is **congestion control**, since only a predictable demand for propagation (based on the number of tickets) can occur.

On the other hand, the drawback is **UX degradation**, which applies to both the ticket mechanism and CL propagation. With CL propagation, rollups must additionally propagate / prepare data for the CL. Moreover, to use the public mempool, users must purchase tickets in advance and predict their demand. The impact of this UX degradation on the public mempool remains unclear.

For explanatory purposes these two aspects were discussed separately, but it should also be noted that they cannot be cleanly separated. CL propagation works best when blob acceptance is gated by static conditions known to the CL, such as prepaid sender accounts (e.g., tickets). One can also imagine situations where blob acceptance changes asynchronously, as in the current blobpool. Similarly, the ticket mechanism is most suitable when blob demand is relatively static. Therefore, comparing these proposals should not be framed solely as a contrast between CL propagation and EL propagation, but should instead be understood together with the additional design implications and resulting trade-offs.


<!--
# Mitigations for sparse blobpool

## On Bosul Attack

(todo:link)

### Impact

공격을 요약하자면 공격자가 false availability를 신호하며 partial blob 트랜잭션(이하 false partial blob)을 victim의 블롭풀에 안착시키긴 뒤 (step 1) sequential nonce 의 트랜잭션을 보내는 공격 (step 2)입니다. 블롭풀의 두가지 역할에 미치는 영향은 다음과 같습니다.

1. 블록 빌딩 측면
- 블록 빌더가 **온체인 nonce에 시퀀셜한 Full blob 트랜잭션**을 사용하여 블록을 만드는 이상 안전합니다.
- Partial blob도 포함하여 블록을 생성하는 경우에는 위험합니다
	- 이에 대한 Risk profiling이 필요합니다.
	- 이러한 빌더는 k를 최솟값보다 더 높게 잡을 수 있습니다.

2. 사전 전파 측면
- Victim의 GetBlobs 성공률이 줄어듭니다.
- 그러나 (1) CL의 전파에 의존할 수 있다는 점 (2) 대규모 공격이 비싸다는 점 때문에 그 영향이 크지 않습니다.

### Mitigations
#### Detecting malicious peers

초기에 찾아진 해결책들은 악의적인 peer를 발견하는 것과 관련한 해결책들이었습니다. 현재 시스템에서 victim은 step 1 과 step 2 모두에서 공격자를 구분할 수 없는데 각각 다음과 같은 이유 때문입니다.

1) Step 1. 트랜잭션 요청에 응답하지 않는 공격자에게 패널티를 주지 않기 때문

- 공격을 어렵게 만들기 위해 이에 관한 피어 스코어링을 도입할 수 있습니다.
- 지금까지 그러한 매커니즘이 존재하지 않았던 이유를 추측하자면 다음과 같습니다
	- 해당 피어가 잠시 바쁘거나 해당 트랜잭션을 evict했을 수 있음
	- 특정 점수 이하로 떨어진 피어를 disconnect 한다면
		- 해당 점수가 특정한 수치인 이상 공격자는 유효한 트랜잭션 데이터를 함께 보내며 자신의 점수를 조작할 수 있음
		- 리소스가 많은 피어의 connection을 우대하는 것이므로 clustering의 우려가 있음

2) Step 2. False partial blob 트랜잭션 이후 nonce 트랜잭션에 대해서는 어떻게 fetch해도 공격이 성립하기 때문

- Random fetch 가 도움이 되지 않습니다.
	- 공격자는 partial blob 요청에 대해서는 partial blob을, full blob 요청에 대해서는 full blob을 응답하면 됩니다.
- False partial blob 트랜잭션으로 인해 이후 트랜잭션의 실행이 막혀 있으며, 이 트랜잭션은 globally available 하지 않기 때문에 블로킹이 해결되지 않을 것입니다.
- Random cell을 추가로 요청하는 것도 도움이 되지 않습니다.
	- 공격은 공격자가 로컬에서 생성한, 오로지 공격자만 전체 데이터를 알고 있는 트랜잭션으로 수행되며 그것이 공격의 핵심입니다.

#### Detecting false partial blob transactions

이후에는 false partial blob을 감지하는 해결책이 논의되었습니다.

- Availability Signal
	- 각 피어는 블롭 트랜잭션을 블롭풀에 넣은 후, 어떤 셀을 가지고 있는지에 대해 브로드캐스트합니다.
	- 피어의 이 메시지들에 기반하여 어떤 피어가 어떤 셀을 가지고 있는지에 대한 world view를 만듭니다.
	- 타이머 감쇠에 따라 피어가 아직도 해당 셀을 가지고 있는지를 확인하고 world view를 업데이트 해야 합니다.
		- 이를 위해 트랜잭션은 블롭풀에 들어온 이후의 시간에 따라 몇가지 단계로 분류됩니다.

이 방식은 확실하게 어떤 트랜잭션이 피어의 어떤 부분에서 가용한지 알 수 있기 때문에 공격의 비용을 올린다는 것입니다. 이러한 정보가 미래의 멤풀 디자인에 도움이 될 수도 있습니다. 예를 들어 트랜잭션을 매번 fetch할 필요 없이 필요할 때에 fetch하는 디자인이나, global availability 보장 등에 사용할 수 있을 것입니다.

그러나 전반적인 멤풀 security 가정을 약화한다는 문제도 있습니다. 이는 Marios attack에서 더 자세히 설명되는데, 안전한 멤풀을 위해 이제는 대다수의 정직한 피어가 가정되어야 한다는 것입니다. 이에 대해 저의 의견은 다음과 같습니다.

- 아래에서 피어의 응답에 의존하지 않고 로컬 멤풀 정책을 적용하는 방식을 논의하겠습니다.
- 이는 어떤 멤풀 샤딩 방식을 취하든 피할 수 없습니다. 
	- 최종적으로는 partial blob 위에서도 안전한 블록 빌딩을 할 수 있어야 할 것이고, 이 경우 global availability 가 필요하기 때문에 결국 honest majority 가정이 필요하게 될 것입니다. 이 부분은 상당히 추측적입니다.


#### Limiting the impact of attack

최근에는 그러한 false partial blob의 가능성을 인정하고 로컬 멤풀 정책을 통해 그 영향력을 제한하는 방식이 논의되었습니다.

- Modulate fetch probability according to nonce
	- 상대적으로 새 계정에 대해서는 항상 full fetch를 수행합니다.
	- 공격의 비용이 증가합니다.
	- 논스가 높은 계정을 구입하거나 값싼 트랜잭션으로 논스를 증가시키는 등의 악의적인 행위가 가능할 수 있습니다.
- 최소 논스 트랜잭션이 partial blob인 account가 쌓을 수 있는 트랜잭션의 수를 4로 제한합니다. 또한 이러한 account들의 트랜잭션 수를 전체 블롭풀의 50%로 제한합니다.
	- 이 경우 eviction은 두 종류의 account들에 대해 각각 일어납니다.


## On async blobs

이것이 async blobs 에 대한 지지나 거부를 말하는 것이 아니라는 점을 언급하고 싶습니다. 최근의 blob streaming 으로 초기 설계가 공개된 async blobs 에 대해 생각하는 것도 중요합니다. 이는 크게 두가지 요소를 포함하는데 하나는 ticket mechanism이고 다른 하나는 CL 전파입니다.

CL 전파의 가장 큰 장점은 scalability 입니다. 여기에 따르면 전파의 reliability를 위해 sparse blobpool은 반드시 일정 비율 이상의 provider가 존재할 것을 요구합니다. 반면 async blobs는 CL의 subnet 을 이용하며 빌더가 아닌 노드들은 어떤 트랜잭션에 대해서도 전체 블롭을 가질 필요가 없습니다.

또한 지금까지 blob의 용도와도 align되는 측면이 있는데, 기본적으로 클라이언트가 blob을 필요로 하는 이유는 availability check 를 위한 것이며 이 check는 CL에서 일어납니다. 따라서 blob을 CL로 옮기는 것이 자연스러워 보일 수 있습니다. 이로 인해 추가되는 EL-CL 커뮤니케이션이 존재하나, 현재 EL은 getBlobs 를 통해 더 큰 블롭 데이터를 전달하고 있다는 점도 고려해야 합니다.

Ticket 방식의 장점은 앞서 말한 공격을 걱정할 필요가 없다는 점이지만, 이는 우리의 mitigation이 얼마나 잘 동작하는가에 따라 큰 장점이 되지 않을 수도 있습니다. 또 다른 장점은 congestion control 측면에서 반드시 전파에 대한 예측 가능한 수요(티켓의 수에 따른)만 발생한다는 것입니다. 

반면 단점은 UX 저하입니다. 이는 ticket과 CL 전파 모두에 적용됩니다. CL 전파로 인해 rollup은 CL에 추가적으로 데이터를 전파해야 합니다. 전파를 위해 블롭을 직접 보내야 하는 CL client의 수는 얼마나 빠르게 포함을 원하는가에 달려 있습니다. 또한 퍼블릭 멤풀을 이용하기 위해서는 사전에 ticket을 구매하고 자신의 수요를 예측해야 합니다. 이러한 UX 저하가 퍼블릭 멤풀에 미칠 영향은 불분명합니다.

설명을 위해 위해 이 둘을 분리하여 장단점을 논의했지만 그렇게 간단히 분리될 수 없다는 점 또한 언급하고 싶습니다. CL 전파는 티켓과 같이 어떤 블롭을 수용할지가 pre-paid sender account와 같은, CL이 알 수 있는 정적인 요소에 의해 gated 될 때에 가장 적합합니다. 블롭의 수용 여부가 현재 블롭풀에서처럼 비동기적으로 변화하는 상황을 대비해 볼 수 있습니다. 또한 티켓 매커니즘은 이러한 정적인 블롭의 수요가 필요한 경우에 가장 적합합니다. 따라서 두 프로포절을 비교하는 것은 CL 전파와 EL 전파의 대립구도만으로 이해될 수 없으며, 그것이 불러오는 추가적인 디자인과 그로 인한 장단점으로 종합적으로 이해되어야 합니다.

-->




