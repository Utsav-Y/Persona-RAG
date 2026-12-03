from unittest.mock import AsyncMock
import pytest
from app.core.questionpaper import question_generator as generator
from app.core.questionpaper import paper_assembler as assembler


def test_parser_handles_fenced_json():
    assert generator._parse_json_array('```json\n[{"question":"What?"}]\n```') == [{'question': 'What?'}]
    assert generator._parse_json_array(None) == []


@pytest.mark.asyncio
async def test_marks_are_fixed_and_invalid_entries_ignored(monkeypatch):
    monkeypatch.setattr(generator.claude_client, 'generate_text', AsyncMock(return_value='[null, 4, {"question":"What?", "options":{"A":"Yes","B":"No","C":"Maybe","D":"Never"}, "correct_answer":"A", "marks":"999"}]'))
    result = await generator.generate_mcqs([], 'Topic', count=1)
    assert len(result) == 1
    assert result[0]['marks'] == 1


@pytest.mark.asyncio
async def test_incomplete_paper_is_not_saved(monkeypatch):
    monkeypatch.setattr(assembler, 'expand_query', AsyncMock(return_value=[]))
    monkeypatch.setattr(assembler, 'search_internet', lambda *args, **kwargs: [{'document': 'context'}])
    monkeypatch.setattr(assembler, 'generate_mcqs', AsyncMock(return_value=[]))
    with pytest.raises(ValueError, match='0 of 1'):
        await assembler.assemble_question_paper('Topic', mcq_count=1, short_count=0, long_count=0, retrieval_mode='internet')
