from abc import ABC, abstractmethod


class Repository(ABC):

    @abstractmethod
    def get(self, filters: dict):
        pass

    @abstractmethod
    def create(self, data: dict):
        pass

    @abstractmethod
    def update(self, id, data: dict):
        pass

    @abstractmethod
    def delete(self, id):
        pass

