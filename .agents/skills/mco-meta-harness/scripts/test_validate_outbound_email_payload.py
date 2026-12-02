#!/usr/bin/env python3
from __future__ import annotations

import copy
import importlib.util
from pathlib import Path

from apply_lonnie_business_signature import HTML_SIGNATURE, PLAIN_SIGNATURE, apply_signature


MODULE_PATH = Path(__file__).with_name("validate_outbound_email_payload.py")
SPEC = importlib.util.spec_from_file_location("email_payload_validator", MODULE_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def main() -> None:
    bad = {
        "mime_type": "multipart/alternative",
        "parts": [
            {
                "mime_type": "text/plain",
                "body": {"content": "### What I heard\n\n**Carlos needs work.**\n\nLonnie"},
            },
            {
                "mime_type": "text/html",
                "body": {"content": "<h3>What I heard</h3><p><strong>Carlos needs work.</strong></p><p>Lonnie</p>"},
            },
        ],
    }
    bad_result = MODULE.validate(bad)
    assert bad_result["status"] == "fail"
    assert bad_result["raw_markdown_leak_count"] == 2
    assert bad_result["signature_status"] == "fail"

    unsigned = {
        "mime_type": "multipart/alternative",
        "parts": [
            {"mime_type": "text/plain", "body": {"content": "What I heard\n\nCarlos needs work.\n\nLonnie"}},
            {"mime_type": "text/html", "body": {"content": "<h3>What I heard</h3><p><strong>Carlos needs work.</strong></p><p>Lonnie</p>"}},
        ],
    }
    unsigned_result = MODULE.validate(unsigned)
    assert unsigned_result["status"] == "fail"
    assert unsigned_result["plain_signature_count"] == 0
    assert unsigned_result["html_signature_count"] == 0

    plain_only = {
        "mime_type": "multipart/alternative",
        "parts": [
            {
                "mime_type": "text/plain",
                "body": {"content": "Carlos needs work.\n\nLonnie\n\n" + PLAIN_SIGNATURE},
            }
        ],
    }
    plain_only_result = MODULE.validate(plain_only)
    assert plain_only_result["status"] == "fail"
    assert plain_only_result["signature_status"] == "fail"

    html_only = {
        "mime_type": "multipart/alternative",
        "parts": [
            {
                "mime_type": "text/html",
                "body": {"content": "<p>Carlos needs work.</p><p>Lonnie</p><br><br>" + HTML_SIGNATURE},
            }
        ],
    }
    html_only_result = MODULE.validate(html_only)
    assert html_only_result["status"] == "fail"
    assert html_only_result["signature_status"] == "fail"

    good = apply_signature(unsigned)
    good_result = MODULE.validate(good)
    assert good_result == {
        "status": "pass",
        "root_mime_type": "multipart/alternative",
        "body_alternative_count": 1,
        "body_path_valid": True,
        "orphan_text_body_count": 0,
        "attached_primary_body_part_count": 0,
        "plain_part_count": 1,
        "html_part_count": 1,
        "raw_markdown_leak_count": 0,
        "raw_markdown_leaks": [],
        "malformed_html_count": 0,
        "plain_signature_count": 1,
        "html_signature_count": 1,
        "plain_lonnie_close_count": 1,
        "html_lonnie_close_count": 1,
        "signature_status": "pass",
        "failures": [],
    }

    assert good["parts"][0]["body"]["content"].endswith(PLAIN_SIGNATURE)
    assert good["parts"][1]["body"]["content"].endswith(HTML_SIGNATURE)
    assert apply_signature(good) == good

    missing_plain_signature = apply_signature(unsigned)
    missing_plain_signature["parts"][0]["body"]["content"] = unsigned["parts"][0]["body"]["content"]
    missing_plain_result = MODULE.validate(missing_plain_signature)
    assert missing_plain_result["status"] == "fail"
    assert missing_plain_result["plain_signature_count"] == 0
    assert missing_plain_result["html_signature_count"] == 1

    missing_html_signature = apply_signature(unsigned)
    missing_html_signature["parts"][1]["body"]["content"] = unsigned["parts"][1]["body"]["content"]
    missing_html_result = MODULE.validate(missing_html_signature)
    assert missing_html_result["status"] == "fail"
    assert missing_html_result["plain_signature_count"] == 1
    assert missing_html_result["html_signature_count"] == 0

    with_attachment = {
        "mime_type": "multipart/mixed",
        "parts": [
            copy.deepcopy(unsigned),
            {
                "mime_type": "application/pdf",
                "body": {"attachment_id": "synthetic-report", "content": "not-mutated"},
            },
        ],
    }
    signed_attachment = apply_signature(with_attachment)
    attachment_result = MODULE.validate(signed_attachment)
    assert attachment_result["status"] == "pass"
    assert attachment_result["root_mime_type"] == "multipart/mixed"
    assert attachment_result["body_alternative_count"] == 1
    assert signed_attachment["parts"][1] == with_attachment["parts"][1]

    text_attachment = {
        "mime_type": "multipart/mixed",
        "parts": [
            copy.deepcopy(unsigned),
            {
                "mime_type": "text/plain",
                "content_disposition": 'attachment; filename="notes.txt"',
                "body": {"attachment_id": "synthetic-notes", "content": "not-mutated"},
            },
        ],
    }
    signed_text_attachment = apply_signature(text_attachment)
    text_attachment_result = MODULE.validate(signed_text_attachment)
    assert text_attachment_result["status"] == "pass"
    assert signed_text_attachment["parts"][1] == text_attachment["parts"][1]

    orphan_html = {
        "mime_type": "multipart/mixed",
        "parts": [
            copy.deepcopy(good),
            {"mime_type": "text/html", "body": {"content": "<p>Unsigned visible sibling</p>"}},
        ],
    }
    orphan_result = MODULE.validate(orphan_html)
    assert orphan_result["status"] == "fail"
    assert orphan_result["orphan_text_body_count"] == 1
    try:
        apply_signature(orphan_html)
    except ValueError as error:
        assert "outside the primary" in str(error)
    else:
        raise AssertionError("orphan text body must be rejected")

    attachment_id_only_orphan = {
        "mime_type": "multipart/mixed",
        "parts": [
            copy.deepcopy(good),
            {
                "mime_type": "text/plain",
                "body": {"attachment_id": "not-proof-of-disposition", "content": "Unsigned visible sibling"},
            },
        ],
    }
    attachment_id_only_result = MODULE.validate(attachment_id_only_orphan)
    assert attachment_id_only_result["status"] == "fail"
    assert attachment_id_only_result["orphan_text_body_count"] == 1

    attached_email_body = copy.deepcopy(unsigned)
    attached_email = {
        "mime_type": "multipart/mixed",
        "parts": [
            {"mime_type": "text/plain", "body": {"content": "Unsigned outer visible body"}},
            {
                "mime_type": "message/rfc822",
                "content_disposition": 'attachment; filename="old-message.eml"',
                "parts": [attached_email_body],
            },
        ],
    }
    attached_email_result = MODULE.validate(attached_email)
    assert attached_email_result["status"] == "fail"
    assert attached_email_result["body_path_valid"] is False
    try:
        apply_signature(attached_email)
    except ValueError as error:
        assert "direct body child" in str(error)
    else:
        raise AssertionError("attached email body must not be selected as the outbound body")

    attached_primary = copy.deepcopy(unsigned)
    attached_primary["content_disposition"] = 'attachment; filename="body.eml"'
    attached_primary_payload = {"mime_type": "multipart/mixed", "parts": [attached_primary]}
    attached_primary_result = MODULE.validate(attached_primary_payload)
    assert attached_primary_result["status"] == "fail"
    assert attached_primary_result["body_path_valid"] is False
    try:
        apply_signature(attached_primary_payload)
    except ValueError as error:
        assert "direct body child" in str(error)
    else:
        raise AssertionError("attachment-marked multipart/alternative cannot be the primary body")

    attached_plain_body = copy.deepcopy(unsigned)
    attached_plain_body["parts"][0]["content_disposition"] = 'attachment; filename="body.txt"'
    attached_plain_result = MODULE.validate(attached_plain_body)
    assert attached_plain_result["status"] == "fail"
    assert attached_plain_result["attached_primary_body_part_count"] == 1
    try:
        apply_signature(attached_plain_body)
    except ValueError as error:
        assert "body parts cannot be attachments" in str(error)
    else:
        raise AssertionError("attachment-marked primary text part cannot be signed")

    wrong_close = {
        "mime_type": "multipart/alternative",
        "parts": [
            {
                "mime_type": "text/plain",
                "body": {"content": "Carlos needs work.\n\nAppreciate ya,\nLonnie\n\n" + PLAIN_SIGNATURE},
            },
            {
                "mime_type": "text/html",
                "body": {"content": "<p>Carlos needs work.</p><p>Appreciate ya,<br>Lonnie</p><br><br>" + HTML_SIGNATURE},
            },
        ],
    }
    wrong_result = MODULE.validate(wrong_close)
    assert wrong_result["status"] == "fail"
    assert wrong_result["plain_lonnie_close_count"] == 0
    assert wrong_result["html_lonnie_close_count"] == 0

    for signoff in (
        "Sincerely,",
        "All the best,",
        "Best regards,",
        "Warm regards,",
        "Warmly,",
        "Respectfully,",
        "With appreciation,",
        "Yours,",
        "Talk soon",
        "Take care",
    ):
        alternate_signoff = {
            "mime_type": "multipart/alternative",
            "parts": [
                {
                    "mime_type": "text/plain",
                    "body": {"content": "Carlos needs work.\n\n" + signoff + "\nLonnie\n\n" + PLAIN_SIGNATURE},
                },
                {
                    "mime_type": "text/html",
                    "body": {"content": "<p>Carlos needs work.</p><p>" + signoff + "<br>Lonnie</p><br><br>" + HTML_SIGNATURE},
                },
            ],
        }
        alternate_result = MODULE.validate(alternate_signoff)
        assert alternate_result["status"] == "fail", signoff

    not_lonnie = {
        "mime_type": "multipart/alternative",
        "parts": [
            {"mime_type": "text/plain", "body": {"content": "Carlos needs work.\n\nThanks\n\n" + PLAIN_SIGNATURE}},
            {"mime_type": "text/html", "body": {"content": "<p>Carlos needs work.</p><p>Thanks</p><br><br>" + HTML_SIGNATURE}},
        ],
    }
    not_lonnie_result = MODULE.validate(not_lonnie)
    assert not_lonnie_result["status"] == "fail"
    assert not_lonnie_result["plain_lonnie_close_count"] == 0
    assert not_lonnie_result["html_lonnie_close_count"] == 0

    malformed = apply_signature(
        {
            "mime_type": "multipart/alternative",
            "parts": [
                {"mime_type": "text/plain", "body": {"content": "Carlos needs work.\n\nLonnie"}},
                {
                    "mime_type": "text/html",
                    "body": {"content": "<p><strong>Carlos needs work.</p><p>Lonnie</p>"},
                },
            ],
        }
    )
    malformed_result = MODULE.validate(malformed)
    assert malformed_result["status"] == "fail"
    assert malformed_result["malformed_html_count"] == 1

    hidden_signature = apply_signature(
        {
            "mime_type": "multipart/alternative",
            "parts": [
                {"mime_type": "text/plain", "body": {"content": "Carlos needs work.\n\nLonnie"}},
                {"mime_type": "text/html", "body": {"content": "<p>Carlos needs work.</p><p>Lonnie</p><!--"}},
            ],
        }
    )
    hidden_result = MODULE.validate(hidden_signature)
    assert hidden_result["status"] == "fail"
    assert hidden_result["malformed_html_count"] == 1

    for hidden_close in (
        "<p>Hello</p><script>Lonnie</script>",
        "<p>Hello</p><style>Lonnie</style>",
        '<p>Hello</p><div style="display:none">Lonnie</div>',
        '<p>Hello</p><div style="display:\tnone">Lonnie</div>',
        '<p>Hello</p><div style="display:\nnone">Lonnie</div>',
        '<p>Hello</p><div style="visibility:\thidden">Lonnie</div>',
        '<p>Hello</p><div style="display:/**/none">Lonnie</div>',
        '<p>Hello</p><div style="visibility:/**/hidden">Lonnie</div>',
        "<p>Hello</p><template>Lonnie</template>",
    ):
        hidden_close_payload = {
            "mime_type": "multipart/alternative",
            "parts": [
                {"mime_type": "text/plain", "body": {"content": "Hello\n\nLonnie"}},
                {"mime_type": "text/html", "body": {"content": hidden_close}},
            ],
        }
        try:
            apply_signature(hidden_close_payload)
        except ValueError as error:
            assert "text/html authored body must close" in str(error)
        else:
            raise AssertionError("hidden HTML text must not satisfy the visible Lonnie close")

    signature_hiding_css = apply_signature(
        {
            "mime_type": "multipart/alternative",
            "parts": [
                {"mime_type": "text/plain", "body": {"content": "Hello\n\nLonnie"}},
                {
                    "mime_type": "text/html",
                    "body": {"content": "<style>.gmail_signature{display:none}</style><p>Hello</p><p>Lonnie</p>"},
                },
            ],
        }
    )
    signature_hiding_result = MODULE.validate(signature_hiding_css)
    assert signature_hiding_result["status"] == "fail"
    assert signature_hiding_result["malformed_html_count"] == 1

    for unfinished_markup in ("<![CDATA[", "<!DOC", "<?xml"):
        hidden_markup = apply_signature(
            {
                "mime_type": "multipart/alternative",
                "parts": [
                    {"mime_type": "text/plain", "body": {"content": "Carlos needs work.\n\nLonnie"}},
                    {
                        "mime_type": "text/html",
                        "body": {"content": "<p>Carlos needs work.</p><p>Lonnie</p>" + unfinished_markup},
                    },
                ],
            }
        )
        hidden_markup_result = MODULE.validate(hidden_markup)
        assert hidden_markup_result["status"] == "fail", unfinished_markup
        assert hidden_markup_result["malformed_html_count"] == 1

    quoted_signature = {
        "mime_type": "multipart/alternative",
        "parts": [
            {
                "mime_type": "text/plain",
                "body": {"content": "New reply\n\nLonnie\n\n" + PLAIN_SIGNATURE + "\n\nQuoted history"},
            },
            {
                "mime_type": "text/html",
                "body": {"content": "<p>New reply</p><p>Lonnie</p><br><br>" + HTML_SIGNATURE + "<blockquote>Quoted history</blockquote>"},
            },
        ],
    }
    quoted_result = MODULE.validate(quoted_signature)
    assert quoted_result["status"] == "fail"
    assert quoted_result["signature_status"] == "fail"

    duplicate_signature = {
        "mime_type": "multipart/alternative",
        "parts": [
            {
                "mime_type": "text/plain",
                "body": {
                    "content": "Old reply\n\nLonnie\n\n"
                    + PLAIN_SIGNATURE
                    + "\n\nNew reply\n\nLonnie\n\n"
                    + PLAIN_SIGNATURE
                },
            },
            {
                "mime_type": "text/html",
                "body": {
                    "content": "<p>Old reply</p><p>Lonnie</p><br><br>"
                    + HTML_SIGNATURE
                    + "<p>New reply</p><p>Lonnie</p><br><br>"
                    + HTML_SIGNATURE
                },
            },
        ],
    }
    duplicate_result = MODULE.validate(duplicate_signature)
    assert duplicate_result["status"] == "fail"
    assert duplicate_result["signature_status"] == "fail"
    try:
        apply_signature(duplicate_signature)
    except ValueError as error:
        assert "out-of-position or quoted business signature" in str(error)
    else:
        raise AssertionError("duplicate or quoted canonical signature must be rejected")
    print("outbound email payload validator: pass")


if __name__ == "__main__":
    main()
