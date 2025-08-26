import pytest

from services.core import subscribe_service


def test_subscribe_insufficient_balance(mocker):
    mocker.patch("app.repos.users_repo.get", return_value={"userId": "u1", "balance": 1000, "email": "a@b.c"})
    mocker.patch("app.repos.funds_repo.get", return_value={"fundId": "1", "name": "FDO-ACCIONES", "minAmount": 250000})
    with pytest.raises(ValueError) as e:
        subscribe_service("u1", "1", 250000)
    assert "No tiene saldo disponible" in str(e.value)
