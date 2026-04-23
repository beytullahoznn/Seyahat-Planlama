from abc import ABC, abstractmethod


class BaseEntity(ABC):
    """Tum varliklar icin ortak davranislar."""

    def __init__(self, entity_id: int) -> None:
        self._entity_id = entity_id

    def entity_id_getir(self) -> int:
        return self._entity_id

    def entity_id_ata(self, value: int) -> None:
        self._entity_id = value

    @abstractmethod
    def gosterim_metni(self) -> str:
        """Polymorphism: alt siniflar temsil metnini kendileri uretir."""

    @abstractmethod
    def to_dict(self) -> dict:
        """Veri serilestirme sozlesmesi."""
