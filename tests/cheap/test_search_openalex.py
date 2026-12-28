import json
from unittest.mock import patch

from sigmund.tools import search_openalex


def test_overlapping_queries_keep_first_match_in_search_order():
    first = {'id': 'https://openalex.org/W1', 'title': 'Pupillometry'}
    second = {'id': 'https://openalex.org/W2', 'title': 'Pupil size'}
    third = {'id': 'https://openalex.org/W3', 'title': 'Pupillometry'}
    with patch('sigmund.tools._openalex.Works.paginate') as paginate:
        paginate.side_effect = [
            [[first, second]],
            [[dict(first, title='Revised title'), third]],
        ]
        _, results, _ = search_openalex(None)(['pupillometry', 'pupil size'])

    assert [(r['openalex_id'], r['title']) for r in json.loads(results)] == [
        (work['id'], work['title']) for work in (first, second, third)
    ]


def test_search_keeps_works_without_ids():
    with patch('sigmund.tools._openalex.Works.paginate') as paginate:
        paginate.return_value = [[{'title': 'Pupil size'},
                                  {'id': None, 'title': 'Pupil dilation'}]]
        _, results, _ = search_openalex(None)('pupil')

    assert [r['title'] for r in json.loads(results)] == [
        'Pupil size', 'Pupil dilation'
    ]
