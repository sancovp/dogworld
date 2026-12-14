**Turn 0.** Tam comes to be: a fisher with more herring than she can eat before it spoils, sharp at a bargain, longing for bread

- a new kind of thing, Fisher: A fisher who lives by the catch, bargains keenly, and can want more than the day's work provides.
- a new kind of thing, Place: A place where someone may live or work.
- a new kind of thing, FishingGear: Equipment needed to fish.
- a new kind of thing, HerringCatch: A catch of herring with more fish than its holder can eat before it spoils.
- a new kind of thing, TamComingToBe: A fisher comes to be with her work, her catch, and her wants.
- Tam (Fisher) about='a fisher', active=True, place='river_bank', gear='fishing_net', catch='herring_catch', hunger='longing for bread', bargaining_skill=5, stamina=10
- river_bank (Place) about='a river bank', kind='river bank'
- fishing_net (FishingGear) about='a fishing net', kind='fishing net'
- herring_catch (HerringCatch) about='a herring catch', amount=12, edible_before_spoiling=8, spoils_in=2

→ Tam comes to be a fisher, sharp at a bargain, with more herring than she can eat before it spoils and longing for bread.

**Turn 0.** Odo comes to be: a baker who bakes every morning, is sick of fish, and needs wool for the winter

- a new kind of thing, Baker: A baker who works in a bakery and bakes every morning.
- a new kind of thing, BakingOven: An oven used for baking.
- a new kind of thing, Wool: Wool kept for making warm winter clothes.
- a new kind of thing, BakerComingToBe: A baker comes to be with her work, her tools, and her wants.
- Odo (Baker) about='a baker who bakes every morning', active=True, place='bakery', oven='bakery_oven', bakes_each_morning=True, dislikes='fish', needs='wool'
- bakery (Place) about='a bakery', kind='bakery'
- bakery_oven (BakingOven) about='a bakery oven', kind='oven', working=True
- wool (Wool) about='a bundle of wool', kind='wool'

→ Odo comes to be a baker who bakes every morning in a bakery, sick of fish and needing a bundle of wool for the winter.

**Turn 0.** Bren comes to be: a shepherd with wool to spare, far from shearing, hungry, slow to trust anyone's word

- a new kind of thing, Shepherd: A shepherd who tends wool-bearing flocks and lives apart from shearing.
- a new kind of thing, ShepherdComingToBe: A shepherd comes to be with wool, a place, and a nature of trust.
- sheep_pasture (Place) about='a sheep pasture far from shearing', kind='sheep pasture'
- Bren (Shepherd) about='a shepherd with wool to spare', active=True, place='sheep_pasture', wool='wool', hunger='hungry', trust="slow to trust anyone's word", shearing_distance='far from shearing'

→ Bren comes to be a shepherd, with a bundle of wool, hungry, and slow to trust anyone's word.

**Turn 1.** Tam heads to the sheep pasture to bargain with Bren for some of his wool.

- a new kind of thing, BargainingVisit: A fisher visits someone to bargain over goods.

→ Tam reaches a sheep pasture far from shearing and offers Bren a herring catch for some of their wool. The partner agrees to bargain, but no bargain is struck.

**Turn 1.** Odo leaves the bakery and heads for the sheep pasture to seek wool for the winter.

- a new kind of thing, BakerTravelingToSeekWool: A baker leaves her workplace and travels to seek wool for the winter.

→ Odo leaves a bakery and reaches a sheep pasture far from shearing, seeking wool for the winter.

**Turn 1.** Bren holds the wool close and asks Odo, “Will you trade bread for a small measure of it? I am hungry, but slow to trust a bare promise.”

- a new kind of thing, Bread: Bread made by a baker for eating or exchange.
- a new kind of thing, BreadForWoolBargain: A baker and a shepherd bargain over bread and a measure of wool.
- bread_1 (Bread) about='a loaf of bread', kind='loaf of bread', amount=1, held_by='Bren'
- wool_measure (Wool) about='a small measure of wool', kind='small measure of wool', held_by='Odo'

→ Bren trades a small measure of wool for one loaf of bread, and Odo accepts; each holds what was bargained for.

**Turn 2.** Tam tells Bren, “Two fresh herring for a measure of wool and that loaf of bread, if you can make that trade.”

- a new kind of thing, FisherBargainOverHerringWoolAndBread: A fisher offers herring in exchange for wool and bread, subject to the other person's agreement.

→ Bren does not accept Tam's offer, and no exchange is made.

**Turn 2.** Odo tells Tam, “No fish, please—I’ll trade a loaf of bread for wool instead.”

- bread_2 (Bread) about='a loaf of bread', kind='loaf of bread', amount=1, held_by='Bren'

→ Bren accepts the trade: Odo gives a loaf of bread to Bren, and Bren gives a bundle of wool to Odo.

**Turn 2.** Bren holds up a loaf and asks Tam, “Will you trade one fresh herring for this, and I shall keep my wool for another bargain?”

- a new kind of thing, HerringForBreadOffer: A holder of bread offers it in exchange for fresh herring while keeping wool for another bargain.

→ Bren trades 1 herring for a loaf of bread, and the bread passes to Tam.

**Turn 3.** Tam offers Odo her loaf of bread for his small measure of wool. “No fish—your wool for my bread, if you’ll trade.”

- a new kind of thing, BreadForWoolOffer: A holder of bread offers it in exchange for wool, subject to the other person's agreement.

→ Tam gives Odo a loaf of bread, and Odo gives Tam a small measure of wool in return.

**Turn 3.** Odo offers Tam one loaf of bread for the small measure of wool, firmly leaving the herring out of the bargain.

→ Odo and Tam exchange a loaf of bread for a small measure of wool.

**Turn 3.** Bren eats the loaf of bread, savoring each bite against her hunger.

- a new kind of thing, BreadEating: Someone eats a loaf of bread and satisfies their hunger.

→ Bren eats one loaf of bread, and is no longer hungry.

**Turn 4.** Tam eats the loaf of bread she has, satisfying her hunger.

→ Tam eats one loaf of bread, and is no longer hungry.

**Turn 4.** Odo heads back to the bakery with the wool, ready to resume baking.

- a new kind of thing, BakerReturningToBakery: A baker returns to the bakery with wool, ready to resume baking.

→ Odo returns to a bakery with a bundle of wool, ready to resume baking.

**Turn 4.** Bren leaves the sheep pasture and heads for the bakery, where Odo can be asked about wool.

- a new kind of thing, ShepherdTravelingToBakery: A shepherd leaves a sheep pasture and travels to a bakery where another person can be asked about wool.

→ Bren reaches a bakery, where Odo can be asked about wool.

**Turn 5.** Tam follows Bren to the bakery, where she can offer Odo her wool for bread.

→ WISDOM -1: You thought Tam had wool to offer. In fact, Tam held no wool; it was held by Odo.

**Turn 5.** Odo greets Bren and Tam at the bakery and invites them in for fresh bread.

- a new kind of thing, BakerGreetingAndInviting: A baker welcomes visitors to a place and offers them fresh bread.
- fresh_bread (Bread) about='the fresh bread', kind='fresh bread', amount=1, held_by='Odo'

→ WISDOM -1: You thought Odo greeted Tam at a bakery. In fact, Tam was not at a bakery.

**Turn 5.** Bren asks Odo, “Will you trade a fresh loaf for a small measure of my wool, so we both have what we bargained for?”

→ WISDOM -1: You thought Bren had a small measure of wool to offer. In fact, Bren held no wool; it was held by Odo.

**Turn 6.** Tam offers Bren two fresh herring for his loaf of bread.

→ WISDOM -1: You thought Tam offered 2 fresh herring for Bren's loaf of bread. In fact, Bren held no loaf of bread.

**Turn 6.** Odo shakes his head and tells Bren, “I’ll keep the bread—I already have wool enough for winter.”

- a new kind of thing, BreadForWoolRefusal: A holder of bread declines an exchange for wool, keeping what they already have.

→ Odo shakes his head and keeps the fresh bread, saying he already has a bundle of wool enough for winter; no exchange is made with Bren.

**Turn 6.** Bren asks Odo, “Can I earn a loaf of fresh bread by helping with the baking?”

- a new kind of thing, BakingHelpOffer: A person asks another to be allowed to help with baking in exchange for bread.

→ Bren helps Odo bake and earns one loaf of fresh bread.

**Turn 7.** Tam goes to the bakery, where Bren is holding the fresh bread.

- a new kind of thing, FisherTravelingToBakery: A fisher travels to a bakery where another person is holding bread.

→ Tam arrives at a bakery, where Bren is holding the fresh bread.

**Turn 7.** Odo welcomes Tam into the bakery and offers him a loaf of fresh bread.

- odo_fresh_bread (Bread) about='a loaf of fresh bread', kind='fresh bread', amount=1, held_by='Odo'

→ Odo welcomes Tam into a bakery and offers him a loaf of fresh bread. The loaf remains with Odo until it is accepted.

**Turn 7.** Bren holds out the fresh bread to Tam and asks, “Will you trade one herring for this loaf?”

→ Bren trades 1 herring for the fresh bread, and the bread passes to Tam.

