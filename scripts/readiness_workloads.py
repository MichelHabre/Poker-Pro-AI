"""Equivalent declared workloads over audited values and owned capabilities."""
from dataclasses import dataclass, field

from poker_pro_ai.adapters.pokerkit_evaluator import PokerKitEvaluator
from poker_pro_ai.core.cards import Card
from poker_pro_ai.core.deck import Deck
from poker_pro_ai.core.game_actions import Action, ActionKind
from poker_pro_ai.core.game_config import GameConfig, PlayerId
from poker_pro_ai.core.hand_engine import HandEngine, binding
from poker_pro_ai.core.hand_types import BranchId, FullHand, HandError, HandId, HandObservation, HandRequest, PublicHandView
from poker_pro_ai.core.trusted_hand import TrustedHand, TrustedHandEngine
from scripts.hand_workloads import IDENTITY, configuration, metadata

Node = FullHand | TrustedHand


def snapshot(node: Node) -> FullHand:
    return node.snapshot if isinstance(node,TrustedHand) else node


@dataclass
class Execution:
    mode: str
    source: str = 'readiness-workload'
    reference: HandEngine = field(init=False)
    trusted: TrustedHandEngine = field(init=False)

    def __post_init__(self) -> None:
        if self.mode not in ('audited','trusted'):
            raise ValueError('Explicit execution boundary required')
        self.reference = HandEngine(PokerKitEvaluator(),IDENTITY)
        self.trusted = TrustedHandEngine(PokerKitEvaluator(),IDENTITY)

    def start(self, name: str = 'hand_0', config: GameConfig | None = None,
              cards: tuple[Card,...] | None = None) -> Node:
        c = configuration((200,200),0) if config is None else config
        d = Deck(seed=17).remaining if cards is None else cards
        h = HandId('local_research',name)
        m = metadata(self.source)
        if self.mode == 'trusted':
            fast = self.trusted.start(h,c,d,m)
            assert fast.state is not None,fast.error
            return fast.state
        slow = self.reference.start(h,c,d,m)
        assert slow.state is not None,slow.error
        return slow.state

    def observe(self, node: Node, player: PlayerId) -> HandObservation:
        outcome = (self.trusted.observe(node,player) if isinstance(node,TrustedHand)
                   else self.reference.observe(node,player))
        assert outcome.observation is not None,outcome.error
        return outcome.observation

    def public(self, node: Node) -> PublicHandView:
        outcome = self.trusted.public(node) if isinstance(node,TrustedHand) else self.reference.public(node)
        assert outcome.view is not None,outcome.error
        return outcome.view

    def request(self, node: Node, request: HandRequest) -> tuple[Node | None,HandError | None]:
        if isinstance(node,TrustedHand):
            fast = self.trusted.act(node,request)
            return fast.state,fast.error
        slow = self.reference.act(node,request)
        return slow.state,slow.error

    def take(self, node: Node, kind: ActionKind, amount: int | None = None) -> Node:
        s = snapshot(node)
        actor = s.betting.snapshot.table.actor
        assert actor is not None
        result,error = self.request(node,HandRequest(binding(s),actor,Action(kind,amount)))
        assert result is not None,error
        return result

    def fork(self, node: Node, label: str) -> Node:
        if isinstance(node,TrustedHand):
            fast = self.trusted.fork(node,BranchId(label))
            assert fast.state is not None,fast.error
            return fast.state
        slow = self.reference.fork(node,BranchId(label))
        assert slow.state is not None,slow.error
        return slow.state

    def passive(self, node: Node) -> Node:
        while snapshot(node).settlement is None:
            actor = snapshot(node).betting.snapshot.table.actor
            assert actor is not None
            view = self.observe(node,actor)
            choice = next(x for x in view.legal if x.kind in (ActionKind.CHECK,ActionKind.CALL))
            node = self.take(node,choice.kind,choice.minimum)
        return node

    def sequence(self, node: Node) -> Node:
        for kind,amount in ((ActionKind.RAISE,6),(ActionKind.CALL,4),(ActionKind.BET,8),
                            (ActionKind.CALL,8),(ActionKind.CHECK,None),(ActionKind.CHECK,None),
                            (ActionKind.BET,12),(ActionKind.CALL,12)):
            node = self.take(node,kind,amount)
        return node

    def long(self, length: int) -> Node:
        node = self.start()
        for _ in range(length):
            s = snapshot(node)
            node = self.take(node,ActionKind.RAISE,s.betting.highest_outstanding+s.betting.info.last_full_increment)
        return node
