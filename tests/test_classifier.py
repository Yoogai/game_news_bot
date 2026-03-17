from game_news_bot.domain.classifier import classify_news, mode_matches


def test_classify_release_date():
    meta = classify_news('Разработчики объявили дату выхода новой RPG')
    assert meta['category'] == 'release_date'
    assert meta['is_novelty'] == 1


def test_mode_matches_releases():
    assert mode_matches('release', 1, 'releases') is True
    assert mode_matches('other', 0, 'releases') is False
