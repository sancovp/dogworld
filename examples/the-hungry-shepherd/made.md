A try that failed, for: Tam comes to be: a fisher with more herring than she can eat before it spoils, sharp at a bargain, longing for bread

    ValueError: the code of TamComingToBe.happen names tam. A class is for anyone: take who it is about from self.by, the event's fields or the agent given

A try that failed, for: Tam comes to be: a fisher with more herring than she can eat before it spoils, sharp at a bargain, longing for bread

    ValueError: the answer states no individual named exactly Tam of a class beneath TemplatedAgent

A try that failed, for: Tam comes to be: a fisher with more herring than she can eat before it spoils, sharp at a bargain, longing for bread

    ValueError: the code of TamComingToBe.happen names Tam. A class is for anyone: take who it is about from self.by, the event's fields or the agent given

## Fisher (turn 0)

```python
class Fisher(TemplatedAgent):
    """A fisher who lives by the catch, bargains keenly, and can want more than the day's work provides."""

    active: bool = Field(default=False, description='Whether the fisher is alive and present')
    place: str = Field(default='', description='The place where the fisher works')
    gear: str = Field(default='', description='The tool by which the fisher works')
    catch: str = Field(default='', description='The catch presently held')
    hunger: str = Field(default='', description='What the fisher presently longs for')
    bargaining_skill: int = Field(default=0, description='How sharp the fisher is at a bargain')
    stamina: int = Field(default=10, description='How much strength the fisher has left')

    def ages(self, world) -> str:
        self.stamina = max(0, self.stamina - 1)
        return ""
```

## Place (turn 0)

```python
class Place(Thing):
    """A place where someone may live or work."""

    kind: str = Field(default='', description='What kind of place it is')
```

## FishingGear (turn 0)

```python
class FishingGear(Thing):
    """Equipment needed to fish."""

    kind: str = Field(default='', description='What kind of fishing equipment it is')
```

## HerringCatch (turn 0)

```python
class HerringCatch(Thing):
    """A catch of herring with more fish than its holder can eat before it spoils."""

    amount: int = Field(default=0, description='How many herring are in the catch')
    edible_before_spoiling: int = Field(default=0, description='How many can be eaten before the catch spoils')
    spoils_in: int = Field(default=0, description='How long the catch will keep before spoiling')
```

## TamComingToBe (turn 0)

```python
class TamComingToBe(Event):
    """A fisher comes to be with her work, her catch, and her wants."""

    agent: str = Field(default='', description='The fisher who comes to be')
    place: str = Field(default='', description='The place where the fisher comes to be')
    gear: str = Field(default='', description='The fishing gear the fisher needs')
    catch: str = Field(default='', description='The catch the fisher has')
    hunger: str = Field(default='', description='What the fisher longs for')
    bargaining_skill: int = Field(default=0, description='How sharp the fisher is at a bargain')

    def happen(self, world) -> str:
        fisher = world.the(self.agent)
        world.the(self.place)
        world.the(self.gear)
        catch = world.the(self.catch)
        fisher.place = self.place
        fisher.gear = self.gear
        fisher.catch = self.catch
        fisher.hunger = self.hunger
        fisher.bargaining_skill = self.bargaining_skill
        fisher.active = True
        return f"{fisher.name.capitalize()} comes to be {fisher.about}, sharp at a bargain, with more herring than she can eat before it spoils and {fisher.hunger}."

    def noticed_by(self, agent, world) -> str:
        fisher = world.the(self.agent)
        if agent.name == fisher.name:
            return f"{fisher.name.capitalize()} feels herself come to be {fisher.about}, sharp at a bargain, with more herring than she can eat before it spoils and {fisher.hunger}."
        return ""
```

## Baker (turn 0)

```python
class Baker(TemplatedAgent):
    """A baker who works in a bakery and bakes every morning."""

    active: bool = Field(default=True, description='Whether the baker is alive and present')
    place: str = Field(default='', description='The place where the baker works')
    oven: str = Field(default='', description='The oven by which the baker works')
    bakes_each_morning: bool = Field(default=True, description='Whether the baker bakes every morning')
    dislikes: str = Field(default='', description='What the baker is sick of')
    needs: str = Field(default='', description='What the baker presently needs')
```

## BakingOven (turn 0)

```python
class BakingOven(Thing):
    """An oven used for baking."""

    kind: str = Field(default='', description='What kind of oven it is')
    working: bool = Field(default=True, description='Whether the oven is in working order')
```

## Wool (turn 0)

```python
class Wool(Thing):
    """Wool kept for making warm winter clothes."""

    kind: str = Field(default='', description='What kind of wool it is')
```

## BakerComingToBe (turn 0)

```python
class BakerComingToBe(Event):
    """A baker comes to be with her work, her tools, and her wants."""

    agent: str = Field(default='', description='The baker who comes to be')
    place: str = Field(default='', description='The place where the baker comes to be')
    oven: str = Field(default='', description='The oven the baker needs')
    bakes_each_morning: bool = Field(default=True, description='Whether the baker bakes every morning')
    dislikes: str = Field(default='', description='What the baker is sick of')
    needs: str = Field(default='', description='What the baker needs')

    def happen(self, world) -> str:
        odo = world.the(self.agent)
        place = world.the(self.place)
        oven = world.the(self.oven)
        needs = world.the(self.needs)
        odo.active = True
        odo.place = place.name
        odo.oven = oven.name
        odo.bakes_each_morning = oven.working
        odo.dislikes = self.dislikes
        odo.needs = needs.name
        return f"{odo.name} comes to be {odo.about} in {place.about}, sick of {odo.dislikes} and needing {needs.about} for the winter."

    def noticed_by(self, agent, world) -> str:
        if agent.name == self.agent:
            odo = world.the(self.agent)
            place = world.the(self.place)
            needs = world.the(self.needs)
            return f"{odo.name} comes to be {odo.about} in {place.about}, sick of {odo.dislikes} and needing {needs.about} for the winter."
        return ""
```

A try that failed, for: Bren comes to be: a shepherd with wool to spare, far from shearing, hungry, slow to trust anyone's word

    ValueError: the code of ShepherdComingToBe.noticed_by names Bren. A class is for anyone: take who it is about from self.by, the event's fields or the agent given

## Shepherd (turn 0)

```python
class Shepherd(TemplatedAgent):
    """A shepherd who tends wool-bearing flocks and lives apart from shearing."""

    active: bool = Field(default=True, description='Whether the shepherd is alive and present')
    place: str = Field(default='', description='The place where the shepherd works')
    wool: str = Field(default='', description='The wool the shepherd has to spare')
    hunger: str = Field(default='', description='What the shepherd presently longs for')
    trust: str = Field(default='', description="How readily the shepherd trusts another's word")
    shearing_distance: str = Field(default='', description='How far the shepherd is from shearing')
```

## ShepherdComingToBe (turn 0)

```python
class ShepherdComingToBe(Event):
    """A shepherd comes to be with wool, a place, and a nature of trust."""

    agent: str = Field(default='', description='The shepherd who comes to be')
    place: str = Field(default='', description='The place where the shepherd comes to be')
    wool: str = Field(default='', description='The wool the shepherd has')
    hunger: str = Field(default='', description='What the shepherd longs for')
    trust: str = Field(default='', description='How the shepherd regards trust')
    shearing_distance: str = Field(default='', description='How far the shepherd is from shearing')

    def happen(self, world) -> str:
        bren = world.the(self.agent)
        place = world.the(self.place)
        wool = world.the(self.wool)
        bren.active = True
        bren.place = place.name
        bren.wool = wool.name
        return f"{bren.name} comes to be a shepherd, with {wool.about}, {bren.hunger}, and {bren.trust}."

    def noticed_by(self, agent, world) -> str:
        if agent.name == self.agent:
            return f"{self.agent} feels herself come to be a shepherd, with wool to spare and hunger under her arm."
        return "A shepherd comes to be with wool to spare, far from shearing, hungry, and slow to trust anyone's word."
```

A try that failed, for: Tam heads to the sheep pasture to bargain with Bren for some of his wool.

    ValueError: the code of BargainingVisit.happen names Tam. A class is for anyone: take who it is about from self.by, the event's fields or the agent given

## BargainingVisit (turn 1)

```python
class BargainingVisit(Event):
    """A fisher visits someone to bargain over goods."""

    partner: str = Field(default='', description='The name of the person whose goods are wanted')

    def happen(self, world) -> str:
        fisher = world.the(self.by)
        partner = world.the(self.partner)
        destination = world.the(partner.place)
        catch = world.the(fisher.catch)
        wool = world.the(partner.wool)

        fisher.place = destination.name

        question = f"{fisher.name} has reached {destination.about}. {fisher.name} offers {catch.about} in exchange for some of your {wool.kind}. Will you bargain with {fisher.name} over that exchange?"
        answer = partner.answers(world, question)
        verdict = world.ask(f'{partner.name} was asked: "{question}" They answered: "{answer}" Does this answer clearly mean that {partner.name} agrees to bargain with {fisher.name}? Answer yes or no.')

        offer = f"{fisher.name} reaches {destination.about} and offers {partner.name} {catch.about} for some of their {wool.kind}."
        if verdict.strip().lower().startswith("yes"):
            result = offer + " The partner agrees to bargain, but no bargain is struck."
        elif verdict.strip().lower().startswith("no"):
            result = offer + " The partner refuses to bargain, and the offer ends there."
        else:
            result = offer + " The partner gives no clear answer, and the offer remains unsettled."

        self.told = result
        return result

    def noticed_by(self, agent, world) -> str:
        if agent.name == self.by or agent.name == self.partner:
            fisher = world.the(self.by)
            partner = world.the(self.partner)
            destination = world.the(partner.place)
            return f"{fisher.name} reaches {destination.about} and offers {partner.name} a {world.the(fisher.catch).about} for some of their {world.the(partner.wool).kind}."
        return ""
```

## BakerTravelingToSeekWool (turn 1)

```python
class BakerTravelingToSeekWool(Event):
    """A baker leaves her workplace and travels to seek wool for the winter."""

    agent: str = Field(default='', description='The baker who travels')
    from_place: str = Field(default='', description='The place the baker leaves')
    destination: str = Field(default='', description='The place the baker travels to')
    purpose: str = Field(default='', description='What the baker seeks')

    def happen(self, world) -> str:
        baker = world.the(self.agent)
        origin = world.the(self.from_place)
        destination = world.the(self.destination)
        if not baker.active:
            world.refuse(f"{self.by} was not present", "the baker was not alive and present")
        if baker.place != self.from_place:
            world.refuse(f"{baker.name} was not at {origin.about}", "the baker had already left")
        baker.place = self.destination
        return f"{self.by} leaves {origin.about} and reaches {destination.about}, seeking {self.purpose}."

    def noticed_by(self, agent, world) -> str:
        if agent.name == self.agent or agent.place == self.destination:
            return f"{self.by} reaches {world.the(self.destination).about}, seeking {self.purpose}."
        return ""
```

A try that failed, for: Bren holds the wool close and asks Odo, “Will you trade bread for a small measure of it? I am hungry, but slow to trust a bare promise.”

    ValueError: the code of BreadForWoolBargain.happen names Bren. A class is for anyone: take who it is about from self.by, the event's fields or the agent given

## Bread (turn 1)

```python
class Bread(Thing):
    """Bread made by a baker for eating or exchange."""

    kind: str = Field(default='bread', description='What kind of bread it is')
    amount: int = Field(default=1, description='How many loaves or portions it contains')
    held_by: str = Field(default='', description='The name of whoever holds the bread')
```

## BreadForWoolBargain (turn 1)

```python
class BreadForWoolBargain(Event):
    """A baker and a shepherd bargain over bread and a measure of wool."""

    partner: str = Field(default='', description='The name of the person whose agreement is needed')
    bread: str = Field(default='', description='The bread offered in the bargain')
    wool: str = Field(default='', description='The measure of wool sought in the bargain')

    def happen(self, world) -> str:
        partner = world.the(self.partner)
        answer = partner.answers(world, self.said)
        agreed = world.ask(f'Does this answer from {partner.name} agree to give one loaf of bread now in exchange for a small measure of wool? Answer only yes or no: {answer}')
        if agreed.strip().lower() != 'yes':
            return f'{partner.name} does not agree to the trade, and {self.by} keeps the wool while the bread stays with {partner.name}.'
        bread = world.the(self.bread)
        wool = world.the(self.wool)
        if bread.held_by != partner.name:
            world.refuse(f'{partner.name} was to offer the bread', f'{bread.held_by} held the bread')
        if wool.held_by != self.by:
            world.refuse(f'{self.by} was to offer the wool', f'{wool.held_by} held the wool')
        bread.held_by = self.by
        wool.held_by = partner.name
        partner.wool = self.wool
        self_by = world.the(self.by)
        self_by.bread = self.bread
        return f'{self.by} trades a small measure of wool for one loaf of bread, and {partner.name} accepts; each holds what was bargained for.'

    def noticed_by(self, agent, world) -> str:
        if agent.name == self.by:
            return f'{self.by} holds the wool close and asks {self.partner} to trade one loaf of bread for a small measure of it.'
        if agent.name == self.partner:
            return f'{self.partner} hears {self.by} ask to trade one loaf of bread for a small measure of wool.'
        return ''
```

A try that failed, for: Tam tells Bren, “Two fresh herring for a measure of wool and that loaf of bread, if you can make that trade.”

    ValueError: the code of FisherBargainOverHerringWoolAndBread.happen names Bren. A class is for anyone: take who it is about from self.by, the event's fields or the agent given

## FisherBargainOverHerringWoolAndBread (turn 2)

```python
class FisherBargainOverHerringWoolAndBread(Event):
    """A fisher offers herring in exchange for wool and bread, subject to the other person's agreement."""

    partner: str = Field(default='', description='The name of the person whose agreement is needed')
    herring_offered: str = Field(default='', description='The catch from which the offered herring comes')
    herring_count: int = Field(default=0, description='The number of herring offered')
    wool_sought: str = Field(default='', description='The wool sought in the bargain')
    bread_sought: str = Field(default='', description='The bread sought in the bargain')

    def happen(self, world) -> str:
        fisher = world.the(self.by)
        partner = world.the(self.partner)
        herring = world.the(self.herring_offered)
        wool = world.the(self.wool_sought)
        bread = world.the(self.bread_sought)

        visits = world.events("BargainingVisit", last=2)
        if not any(
            getattr(visit, "by", "") == fisher.name
            and getattr(visit, "partner", "") == partner.name
            for visit in visits
        ):
            world.refuse(
                f"{fisher.name} was bargaining with {partner.name}",
                f"{fisher.name} had not gone to bargain with {partner.name}"
            )

        if not any(catch.name == herring.name for catch in world.things("HerringCatch")):
            world.refuse(
                f"{fisher.name} offered fresh herring",
                "there was no herring catch to offer"
            )
        if herring.amount < self.herring_count:
            world.refuse(
                f"{fisher.name} offered {self.herring_count} fresh herring",
                f"the catch held only {herring.amount} herring"
            )
        if not any(item.name == wool.name for item in world.things("Wool")):
            world.refuse(
                f"{partner.name} was asked for a measure of wool",
                "there was no measure of wool to offer"
            )
        if not any(item.name == bread.name for item in world.things("Bread")):
            world.refuse(
                f"{partner.name} was asked for a loaf of bread",
                "there was no loaf of bread to offer"
            )

        question = (
            f"{fisher.name} offers {self.herring_count} fresh herring for {wool.about} "
            f"and {bread.about}. Do you, {partner.name}, accept this exchange? "
            "Answer in your own words."
        )
        reply = partner.answers(world, question)
        verdict = world.ask(
            f"{partner.name} was asked: {question} Their reply was: {reply} "
            "Does the reply clearly accept the exchange? Answer only YES or NO."
        ).strip().upper()

        if not verdict.startswith("YES"):
            return f"{partner.name} does not accept {fisher.name}'s offer, and no exchange is made."

        if wool.held_by != partner.name:
            world.refuse(
                f"{partner.name} was asked to give {wool.about}",
                f"{partner.name} no longer held that wool"
            )
        if bread.held_by != partner.name:
            world.refuse(
                f"{partner.name} was asked to give {bread.about}",
                f"{partner.name} no longer held that bread"
            )

        herring.amount = herring.amount - self.herring_count
        wool.held_by = fisher.name
        bread.held_by = fisher.name
        return (
            f"{fisher.name} gives {partner.name} {self.herring_count} fresh herring "
            f"and receives {wool.about} and {bread.about}."
        )

    def noticed_by(self, agent, world) -> str:
        fisher = world.the(self.by)
        partner = world.the(self.partner)
        herring = world.the(self.herring_offered)
        wool = world.the(self.wool_sought)
        bread = world.the(self.bread_sought)

        if agent.name == fisher.name:
            return (
                f"{fisher.name} offers {self.herring_count} fresh herring for {wool.about} "
                f"and {bread.about}."
            )
        if agent.name == partner.name:
            return (
                f"{partner.name} hears {fisher.name} offer {self.herring_count} fresh herring "
                f"for {wool.about} and {bread.about}."
            )

        same_place = (
            getattr(agent, "place", "") == getattr(fisher, "place", "")
            and getattr(fisher, "place", "") == getattr(partner, "place", "")
        )
        if same_place and getattr(agent, "active", True):
            return (
                f"{agent.name} sees {fisher.name} offer {self.herring_count} fresh herring "
                f"for {wool.about} and {bread.about}."
            )
        return ""
```

A try that failed, for: Odo tells Tam, “No fish, please—I’ll trade a loaf of bread for wool instead.”

    ValueError: the answer states no individual event_8 of the class Event or a class beneath it

A try that failed, for: Bren holds up a loaf and asks Tam, “Will you trade one fresh herring for this, and I shall keep my wool for another bargain?”

    ValueError: the code of HerringForBreadOffer.noticed_by names Bren. A class is for anyone: take who it is about from self.by, the event's fields or the agent given

## HerringForBreadOffer (turn 2)

```python
class HerringForBreadOffer(Event):
    """A holder of bread offers it in exchange for fresh herring while keeping wool for another bargain."""

    partner: str = Field(default='', description='The fisher whose agreement is needed')
    herring_offered: str = Field(default='', description='The catch from which the herring comes')
    herring_count: int = Field(default=0, description='The number of herring offered')
    bread_offered: str = Field(default='', description='The loaf offered in exchange')
    place: str = Field(default='', description='Where the offer is made')

    def happen(self, world) -> str:
        partner = world.the(self.partner)
        catch = world.the(self.herring_offered)
        bread = world.the(self.bread_offered)
        if bread.held_by != self.by:
            world.refuse("the loaf was offered by its holder", "the holder was " + bread.held_by)
        if catch.spoils_in <= 0:
            world.refuse("one fresh herring was offered", "the herring catch had already spoiled")
        if catch.amount < self.herring_count:
            world.refuse("one fresh herring was offered", "the catch did not contain enough herring")
        answer = partner.answers(world, self.by + " offers " + str(self.herring_count) + " herring for " + bread.about + ", keeping the wool for another bargain. Do you agree to the trade?")
        if world.ask("Does this answer mean that the partner agrees to the trade? Answer yes or no: " + answer).strip().lower().startswith("yes"):
            catch.amount = catch.amount - self.herring_count
            bread.held_by = partner.name
            return self.by + " trades " + str(self.herring_count) + " herring for " + bread.about + ", and the bread passes to " + partner.name + "."
        return self.by + " offers " + str(self.herring_count) + " herring for " + bread.about + ", but no exchange is made."

    def noticed_by(self, agent, world) -> str:
        if agent.name == self.by or agent.name == self.partner:
            return self.by + " holds up a loaf and offers one fresh herring for it, keeping the wool for another bargain."
        if getattr(agent, "place", "") == self.place:
            return self.by + " holds up a loaf and offers one fresh herring for it, keeping the wool for another bargain."
        return ""
```

## BreadForWoolOffer (turn 3)

```python
class BreadForWoolOffer(Event):
    """A holder of bread offers it in exchange for wool, subject to the other person's agreement."""

    partner: str = Field(default='', description='The person whose agreement is needed')
    bread: str = Field(default='', description='The bread offered')
    wool: str = Field(default='', description='The wool sought')

    def happen(self, world) -> str:
        bread = world.the(self.bread)
        wool = world.the(self.wool)
        if bread.held_by != self.by:
            world.refuse(f"{self.by} offered {bread.about}", f"{self.by} did not hold {bread.about}")
        if wool.held_by != self.partner:
            world.refuse(f"{self.partner} was asked for {wool.about}", f"{self.partner} did not hold {wool.about}")
        question = (
            f"{self.by} offers {bread.about} in exchange for {wool.about}. "
            "Do you accept this exchange? Answer yes or no."
        )
        answer = world.the(self.partner).answers(world, question)
        agreement = world.ask(
            "Does this answer accept the exchange? Reply only yes or no. Answer: " + answer
        ).strip().lower()
        if not agreement.startswith("yes"):
            return f"{self.by} offers {bread.about} to {self.partner} for {wool.about}, and no exchange is made."
        bread.held_by = self.partner
        wool.held_by = self.by
        return f"{self.by} gives {self.partner} {bread.about}, and {self.partner} gives {self.by} {wool.about} in return."

    def noticed_by(self, agent, world) -> str:
        if agent.name == self.by:
            return f"{self.by} makes the offer and hears the answer."
        if agent.name == self.partner:
            return f"{self.by} offers bread in exchange for wool and asks {agent.name} to decide."
        return ""
```

## BreadEating (turn 3)

```python
class BreadEating(Event):
    """Someone eats a loaf of bread and satisfies their hunger."""

    agent: str = Field(default='', description='The person who eats the bread')
    bread: str = Field(default='', description='The bread that is eaten')
    place: str = Field(default='', description='Where the bread is eaten')

    def happen(self, world) -> str:
        agent = world.the(self.agent)
        bread = world.the(self.bread)
        if bread.held_by != agent.name:
            world.refuse(
                f"{agent.name} ate the bread",
                f"the bread was held by {bread.held_by}, not {agent.name}"
            )
        if bread.amount < 1:
            world.refuse(
                f"{agent.name} ate a loaf of bread",
                "there was no bread left to eat"
            )
        quantity = bread.amount
        bread.amount = bread.amount - 1
        if bread.amount == 0:
            world.end(self.bread)
        agent.hunger = "satisfied"
        food = "one loaf of bread" if quantity == 1 else f"{quantity} loaves of bread"
        return f"{self.by} eats {food}, and is no longer hungry."

    def noticed_by(self, agent, world) -> str:
        eater = world.the(self.agent)
        if agent.name == eater.name:
            return self.told
        if agent.place == self.place:
            return self.told
        return ""
```

## BakerReturningToBakery (turn 4)

```python
class BakerReturningToBakery(Event):
    """A baker returns to the bakery with wool, ready to resume baking."""

    agent: str = Field(default='', description='The baker who returns')
    from_place: str = Field(default='', description='The place the baker leaves')
    destination: str = Field(default='', description='The bakery the baker returns to')
    wool: str = Field(default='', description='The wool carried back')
    purpose: str = Field(default='', description='What the baker will do on returning')

    def happen(self, world) -> str:
        baker = world.the(self.agent)
        destination = world.the(self.destination)
        wool = world.the(self.wool)
        baker.place = self.destination
        return f"{baker.name} returns to {destination.about} with {wool.about}, ready to resume baking."

    def noticed_by(self, agent, world) -> str:
        if agent.name == self.agent:
            return f"{agent.name} notices that they have returned to the bakery with the wool."
        return f"The return to the bakery is noticed by {agent.name}."
```

## ShepherdTravelingToBakery (turn 4)

```python
class ShepherdTravelingToBakery(Event):
    """A shepherd leaves a sheep pasture and travels to a bakery where another person can be asked about wool."""

    agent: str = Field(default='', description='The shepherd who travels')
    from_place: str = Field(default='', description='The place the shepherd leaves')
    destination: str = Field(default='', description='The bakery the shepherd travels to')
    partner: str = Field(default='', description='The person who may be asked about wool')
    purpose: str = Field(default='', description='Why the shepherd travels')

    def happen(self, world) -> str:
        shepherd = world.the(self.agent)
        origin = world.the(self.from_place)
        destination = world.the(self.destination)
        partner = world.the(self.partner)

        if shepherd.place != self.from_place:
            world.refuse(
                f"{self.by} was already at {destination.about}",
                f"{self.by} was at {world.the(shepherd.place).about}"
            )

        if destination.kind != "bakery":
            world.refuse(
                f"{self.by} was headed for {destination.about}",
                f"{destination.about} was not a bakery"
            )

        if not getattr(partner, "active", True) or partner.place != self.destination:
            world.refuse(
                f"{self.by} expected to find {self.partner} at {destination.about}",
                f"{self.partner} was not present at {destination.about}"
            )

        shepherd.place = self.destination
        return f"{self.by} reaches {destination.about}, where {self.partner} can be asked about wool."

    def noticed_by(self, agent, world) -> str:
        origin = world.the(self.from_place)
        destination = world.the(self.destination)

        if agent.name == self.agent:
            return f"{self.by} leaves {origin.about} and reaches {destination.about}, where {self.partner} can be asked about wool."

        if agent.name == self.partner and getattr(world.the(agent.name), "place", "") == self.destination:
            return f"{agent.name} sees {self.by} arrive at {destination.about}."

        if getattr(world.the(agent.name), "place", "") == self.from_place:
            return f"{agent.name} sees {self.by} leave {origin.about} for {destination.about}."

        return ""
```

## BakerGreetingAndInviting (turn 5)

```python
class BakerGreetingAndInviting(Event):
    """A baker welcomes visitors to a place and offers them fresh bread."""

    agent: str = Field(default='', description='The baker who greets the visitors')
    guest_one: str = Field(default='', description='The first visitor greeted')
    guest_two: str = Field(default='', description='The second visitor greeted')
    place: str = Field(default='', description='The place where the baker receives the visitors')
    bread: str = Field(default='', description='The fresh bread offered to the visitors')

    def happen(self, world) -> str:
        baker = world.the(self.agent)
        guest_one = world.the(self.guest_one)
        guest_two = world.the(self.guest_two)
        place = world.the(self.place)
        bread = world.the(self.bread)

        if baker.place != self.place:
            world.refuse(f"{baker.name} greeted the visitors at {place.about}", f"{baker.name} was not at {place.about}")
        if guest_one.place != self.place:
            world.refuse(f"{baker.name} greeted {guest_one.name} at {place.about}", f"{guest_one.name} was not at {place.about}")
        if guest_two.place != self.place:
            world.refuse(f"{baker.name} greeted {guest_two.name} at {place.about}", f"{guest_two.name} was not at {place.about}")
        if bread.held_by != self.agent:
            world.refuse(f"{baker.name} offered {bread.about} to the visitors", f"{bread.about} was not held by {baker.name}")

        return f"{baker.name} greets {guest_one.name} and {guest_two.name} at {place.about} and invites them in for {bread.about}."

    def noticed_by(self, agent, world) -> str:
        if agent.name in (self.agent, self.guest_one, self.guest_two):
            baker = world.the(self.agent)
            guest_one = world.the(self.guest_one)
            guest_two = world.the(self.guest_two)
            return f"{agent.name} sees {baker.name} greet {guest_one.name} and {guest_two.name} and invite them in for fresh bread."
        return ""
```

A try that failed, for: Tam offers Bren two fresh herring for his loaf of bread.

    ValueError: the code of FisherBargainOverHerringWoolAndBread.happen names Tam. A class is for anyone: take who it is about from self.by, the event's fields or the agent given

## BreadForWoolRefusal (turn 6)

```python
class BreadForWoolRefusal(Event):
    """A holder of bread declines an exchange for wool, keeping what they already have."""

    partner: str = Field(default='', description='The person whose proposed exchange is declined')
    bread: str = Field(default='', description='The bread that is kept')
    wool: str = Field(default='', description='The wool already held')

    def happen(self, world) -> str:
        partner = world.the(self.partner)
        bread = world.the(self.bread)
        wool = world.the(self.wool)
        if bread.held_by != self.by:
            world.refuse(f"{self.by} kept {bread.about}", f"{bread.held_by} held it")
        if wool.held_by != self.by:
            world.refuse(f"{self.by} already had {wool.about}", f"{wool.held_by} held it")
        return f"{self.by} shakes his head and keeps {bread.about}, saying he already has {wool.about} enough for winter; no exchange is made with {partner.name}."

    def noticed_by(self, agent, world) -> str:
        if agent.name == self.by:
            return f"{self.by} shakes his head and refuses the proposed trade."
        if agent.name == self.partner:
            return f"{self.by} shakes his head and tells {agent.name} that the bread will be kept because the wool is already sufficient for winter."
        return ""
```

## BakingHelpOffer (turn 6)

```python
class BakingHelpOffer(Event):
    """A person asks another to be allowed to help with baking in exchange for bread."""

    agent: str = Field(default='', description='The person offering the help')
    partner: str = Field(default='', description='The person whose agreement is needed')
    place: str = Field(default='', description='Where the help will be given')
    bread: str = Field(default='', description='The loaf to be earned')
    task: str = Field(default='', description='The work to be done')

    def happen(self, world) -> str:
        answer = world.the(self.partner).answers(world, self.said)
        decision = world.ask(f"Does this answer mean that {self.partner} agrees to let {self.agent} help with baking? Answer yes or no: {answer}").lower()
        if "yes" in decision:
            bread = world.the(self.bread)
            bread.held_by = self.agent
            return f"{self.agent} helps {self.partner} bake and earns one loaf of fresh bread."
        return f"{self.partner} does not agree to let {self.agent} earn a loaf of bread by helping with the baking."

    def noticed_by(self, agent, world) -> str:
        if agent.name == self.agent:
            return f"{self.agent} asks {self.partner} for permission to help with baking and earn a loaf of bread."
        return ""
```

## FisherTravelingToBakery (turn 7)

```python
class FisherTravelingToBakery(Event):
    """A fisher travels to a bakery where another person is holding bread."""

    agent: str = Field(default='', description='The fisher who travels')
    from_place: str = Field(default='', description='The place the fisher leaves')
    destination: str = Field(default='', description='The bakery the fisher travels to')
    partner: str = Field(default='', description='The person holding the bread at the bakery')
    purpose: str = Field(default='', description='Why the fisher travels')

    def happen(self, world) -> str:
        fisher = world.the(self.agent)
        destination = world.the(self.destination)
        partner = world.the(self.partner)
        fisher.place = self.destination
        return f"{self.by} arrives at {destination.about}, where {partner.name} is holding the fresh bread."

    def noticed_by(self, agent, world) -> str:
        if agent.name == self.agent or world.the(agent.name).place == self.destination:
            destination = world.the(self.destination)
            partner = world.the(self.partner)
            return f"{agent.name} sees {self.by} arrive at {destination.about}, where {partner.name} is holding the fresh bread."
        return ""
```

