## OldFarmyardDog (turn 0)

```python
class OldFarmyardDog(TemplatedAgent):
    """An old farmyard dog, half deaf and forever certain that an owl has just been heard."""

    age: int = Field(default=0, description='How many years the dog has lived')
    place: str = Field(default='farmyard', description='The place where the dog is')
```

## Farmyard (turn 0)

```python
class Farmyard(Thing):
    """The old farmyard where the dog lives."""

    ground: str = Field(default='earth', description='What lies beneath the farmyard')
```

## ComingToBe (turn 0)

```python
class ComingToBe(Event):
    """Someone comes to be in a place."""

    subject: str = Field(default='', description='The one who comes to be')
    place: str = Field(default='', description='The place where the one comes to be')

    def happen(self, world) -> str:
        subject = world.the(self.subject)
        place = world.the(self.place)
        subject.place = place.name
        subject.age = 0
        return f"{subject.name} comes to be: {subject.about}, half deaf, forever sure he has just heard an owl."

    def noticed_by(self, agent, world) -> str:
        if agent.name == self.subject:
            return f"{agent.name} notices that he has come to be in {world.the(self.place).about}."
        return ""
```

## Farmer (turn 0)

```python
class Farmer(TemplatedAgent):
    """A farmer whose life is bound to a place, its work, and the people and tasks familiar there."""

    age: int = Field(default=0, description='How many years the farmer has lived')
    place: str = Field(default='', description='The place where the farmer lives and works')
    tired: bool = Field(default=False, description='Whether the farmer is worn out')
    harvest: str = Field(default='', description='The harvest whose work has left the farmer tired')
    fond_of: str = Field(default='', description='The person or thing the farmer is fond of')
    wants: str = Field(default='', description='What the farmer most wants to do')

    def ages(self, world) -> None:
        self.age += 1
```

## Harvest (turn 0)

```python
class Harvest(Thing):
    """The gathered work of a season's harvest."""

    place: str = Field(default='', description='The place where the harvest was gathered')
    finished: bool = Field(default=False, description='Whether the harvest has been brought in')
```

## Soup (turn 0)

```python
class Soup(Thing):
    """A serving of soup belonging to someone."""

    owner: str = Field(default='', description='The person the soup belongs to')
    finished: bool = Field(default=False, description='Whether the soup has been finished')
```

A try that failed, for: Rex lifts his head and calls toward the fields, “Did you hear that?”

    ValueError: the code of CallingOut.noticed_by names Rex. A class is for anyone: take who it is about from self.by, the event's fields or the agent given

## CallingOut (turn 1)

```python
class CallingOut(Event):
    """Someone calls out, asking whether another sound was heard."""

    toward: str = Field(default='', description='The direction or place toward which the call is made')

    def happen(self, world) -> str:
        return f"{self.by} lifts his head and calls toward {self.toward}, asking whether anyone heard."

    def noticed_by(self, agent, world) -> str:
        caller = world.the(self.by)
        if agent.name == self.by:
            return f"{agent.name} knows they called toward {self.toward}."
        caller_place = getattr(caller, "place", "")
        if caller_place and getattr(agent, "place", "") == caller_place:
            return f"{agent.name} hears {caller.name} call toward {self.toward}."
        return ""
```

A try that failed, for: Hilda calls toward the fields, “Rex, come back here, please.”

    ValueError: the code of CallingOut.happen names Hilda. A class is for anyone: take who it is about from self.by, the event's fields or the agent given

## Fields (turn 1)

```python
class Fields(Thing):
    """The open fields beyond the farmyard."""
```

## TrottingToward (turn 2)

```python
class TrottingToward(Event):
    """Someone trots toward a place, believing something is waiting there."""

    destination: str = Field(default='', description='The place toward which the one trots')
    believed_kind: str = Field(default='', description='The kind of thing believed to be waiting')
    belief: str = Field(default='', description='What is believed to be waiting')

    def happen(self, world) -> str:
        destination = world.the(self.destination)
        candidates = [thing for thing in world.things("Thing") if type(thing).__name__ == self.believed_kind]
        if not any(getattr(thing, "place", None) == destination.name for thing in candidates):
            world.refuse(self.belief, f"there was no {self.believed_kind.lower()} waiting in {destination.about}")
            return f"{self.by} does not trot toward {destination.about}, for nothing of that kind is waiting there."
        dog = world.the(self.by)
        dog.place = destination.name
        return f"{self.by} trots toward {destination.about}, where a {self.believed_kind.lower()} is waiting."

    def noticed_by(self, agent, world) -> str:
        if agent.name == self.by:
            destination = world.the(self.destination)
            return f"{agent.name} notices {self.by} trotting toward {destination.about}, believing {self.belief}."
        if getattr(agent, "place", None) == self.destination:
            destination = world.the(self.destination)
            return f"{agent.name} sees {self.by} trotting toward {destination.about}."
        return ""
```

## StirringSoup (turn 2)

```python
class StirringSoup(Event):
    """Someone stirs a bowl of soup in a place."""

    soup: str = Field(default='', description='The soup that is stirred')
    place: str = Field(default='', description='The place where the stirring happens')

    def happen(self, world) -> str:
        soup = world.the(self.soup)
        place = world.the(self.place)
        if soup.finished:
            world.refuse("the soup was already finished", "the soup had already been finished")
        soup.stirred = True
        return f"{self.by} stirs {soup.about} beside {place.about}, and the soup is stirred."

    def noticed_by(self, agent, world) -> str:
        if getattr(agent, "place", "") == self.place:
            soup = world.the(self.soup)
            return f"{agent.name} sees {self.by} stirring {soup.about}."
        return ""
```

## Stove (turn 3)

```python
class Stove(Thing):
    """A stove beside which food can be prepared."""

    place: str = Field(default='', description='The place where the stove stands')
```

## RestingBesideStove (turn 3)

```python
class RestingBesideStove(Event):
    """Someone comes to rest beside a stove and watches something there."""

    subject: str = Field(default='', description='The one who comes to rest')
    companion: str = Field(default='', description='The person the subject comes over to')
    stove: str = Field(default='', description='The stove beside which the subject rests')
    soup: str = Field(default='', description='The soup the subject watches')
    place: str = Field(default='', description='The place where it happens')

    def happen(self, world) -> str:
        subject = world.the(self.subject)
        companion = world.the(self.companion)
        stove = world.the(self.stove)
        soup = world.the(self.soup)
        world.the(self.place)
        return f"{subject.name} pads over to {companion.name} and rests his chin beside {stove.about}, watching {soup.about} hopefully."

    def noticed_by(self, agent, world) -> str:
        subject = world.the(self.subject)
        companion = world.the(self.companion)
        stove = world.the(self.stove)
        soup = world.the(self.soup)
        if agent.name == subject.name:
            return f"{subject.name} rests beside {stove.about}, watching {soup.about} hopefully."
        if agent.name == companion.name:
            return f"{companion.name} sees {subject.name} come over and rest beside {stove.about}, watching {soup.about}."
        return ""
```

## HopefulWhine (turn 4)

```python
class HopefulWhine(Event):
    """A low, hopeful whine directed toward someone."""

    subject: str = Field(default='', description='The one who gives the whine')
    toward: str = Field(default='', description='The one toward whom the whine is directed')

    def happen(self, world) -> str:
        subject = world.the(self.subject)
        toward = world.the(self.toward)
        return f"{subject.name} looks up at {toward.name} and gives a low, hopeful whine."

    def noticed_by(self, agent, world) -> str:
        subject = world.the(self.subject)
        toward = world.the(self.toward)
        if agent.name == self.toward:
            return f"{subject.name} gives {toward.name} a low, hopeful whine, and {toward.name} hears it."
        if agent.name == self.subject:
            return f"{subject.name} looks up at {toward.name} and gives a low, hopeful whine."
        return ""
```

## SoupNearlyReady (turn 4)

```python
class SoupNearlyReady(Event):
    """Someone tells another person that a serving of soup is nearly ready."""

    subject: str = Field(default='', description='The one who speaks')
    addressee: str = Field(default='', description='The one addressed')
    soup: str = Field(default='', description='The soup said to be nearly ready')

    def happen(self, world) -> str:
        subject = world.the(self.subject)
        addressee = world.the(self.addressee)
        soup = world.the(self.soup)
        if soup.finished:
            world.refuse("the soup was nearly ready", "the soup had already been finished")
        if not soup.warm:
            world.refuse("the soup was nearly ready", "the soup had stopped being warm")
        if not soup.stirred:
            world.refuse("the soup was nearly ready", "the soup had not been stirred")
        return f"{subject.name} tells {addressee.name} that {soup.about} is nearly ready."

    def noticed_by(self, agent, world) -> str:
        subject = world.the(self.subject)
        addressee = world.the(self.addressee)
        soup = world.the(self.soup)
        if agent.name == self.addressee:
            return f"{subject.name} tells {agent.name} that {soup.about} is nearly ready."
        if agent.name == self.subject:
            return f"{subject.name} looks down at {addressee.name} and says that {soup.about} is nearly ready."
        return ""
```

A try that failed, for: 

    ValueError: Rex already lives in this world; World put back as it last worked

