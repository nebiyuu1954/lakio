import type { CodeVariant } from '../components/CodeSample';
import { API_ORIGIN } from './site';

const KEY = 'lk_test_your_key';

/** The homepage's "send your first email" request, matching POST /v1/emails. */
export const sendEmailSamples: readonly CodeVariant[] = [
  {
    language: 'cURL',
    code: `curl -X POST ${API_ORIGIN}/v1/emails \\
  -H "Authorization: Bearer ${KEY}" \\
  -H "Content-Type: application/json" \\
  -d '{
    "from": "AddisPay <otp@addispay.et>",
    "to": ["abebe@example.com"],
    "subject": "Your login code",
    "html": "<p>Your code is <b>482913</b></p>"
  }'`,
  },
  {
    language: 'Python',
    code: `import requests

response = requests.post(
    "${API_ORIGIN}/v1/emails",
    headers={"Authorization": "Bearer ${KEY}"},
    json={
        "from": "AddisPay <otp@addispay.et>",
        "to": ["abebe@example.com"],
        "subject": "Your login code",
        "html": "<p>Your code is <b>482913</b></p>",
    },
)
print(response.json())`,
  },
  {
    language: 'Node.js',
    code: `const response = await fetch("${API_ORIGIN}/v1/emails", {
  method: "POST",
  headers: {
    Authorization: "Bearer ${KEY}",
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    from: "AddisPay <otp@addispay.et>",
    to: ["abebe@example.com"],
    subject: "Your login code",
    html: "<p>Your code is <b>482913</b></p>",
  }),
});
console.log(await response.json());`,
  },
  {
    language: 'PHP',
    code: `$ch = curl_init("${API_ORIGIN}/v1/emails");
curl_setopt_array($ch, [
    CURLOPT_POST => true,
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_HTTPHEADER => [
        "Authorization: Bearer ${KEY}",
        "Content-Type: application/json",
    ],
    CURLOPT_POSTFIELDS => json_encode([
        "from" => "AddisPay <otp@addispay.et>",
        "to" => ["abebe@example.com"],
        "subject" => "Your login code",
        "html" => "<p>Your code is <b>482913</b></p>",
    ]),
]);
echo curl_exec($ch);`,
  },
];

/** What the API answers: accepted and queued, not yet delivered. */
export const sendEmailResponse = `HTTP/1.1 202 Accepted

{
  "id": "8c0b6f2e-…",
  "status": "queued"
}`;

/** The Email API page: a batch of receipts with a retry-safe key, matching POST /v1/emails/batch. */
export const batchSamples: readonly CodeVariant[] = [
  {
    language: 'cURL',
    code: `curl -X POST ${API_ORIGIN}/v1/emails/batch \\
  -H "Authorization: Bearer ${KEY}" \\
  -H "Content-Type: application/json" \\
  -H "Idempotency-Key: receipts-2026-12-16" \\
  -d '{
    "emails": [
      {
        "from": "AddisPay <billing@addispay.et>",
        "to": ["abebe@example.com"],
        "subject": "Your receipt",
        "html": "<p>Thank you for your payment of 250 birr.</p>"
      },
      {
        "from": "AddisPay <billing@addispay.et>",
        "to": ["hana@example.com"],
        "subject": "Your receipt",
        "html": "<p>Thank you for your payment of 400 birr.</p>"
      }
    ]
  }'`,
  },
  {
    language: 'Python',
    code: `import requests

receipts = [
    {"to": ["abebe@example.com"], "amount": 250},
    {"to": ["hana@example.com"], "amount": 400},
]
response = requests.post(
    "${API_ORIGIN}/v1/emails/batch",
    headers={
        "Authorization": "Bearer ${KEY}",
        "Idempotency-Key": "receipts-2026-12-16",
    },
    json={
        "emails": [
            {
                "from": "AddisPay <billing@addispay.et>",
                "to": r["to"],
                "subject": "Your receipt",
                "html": f"<p>Thank you for your payment of {r['amount']} birr.</p>",
            }
            for r in receipts
        ]
    },
)
print(response.json())`,
  },
  {
    language: 'Node.js',
    code: `const receipts = [
  { to: ["abebe@example.com"], amount: 250 },
  { to: ["hana@example.com"], amount: 400 },
];
const response = await fetch("${API_ORIGIN}/v1/emails/batch", {
  method: "POST",
  headers: {
    Authorization: "Bearer ${KEY}",
    "Content-Type": "application/json",
    "Idempotency-Key": "receipts-2026-12-16",
  },
  body: JSON.stringify({
    emails: receipts.map((r) => ({
      from: "AddisPay <billing@addispay.et>",
      to: r.to,
      subject: "Your receipt",
      html: \`<p>Thank you for your payment of \${r.amount} birr.</p>\`,
    })),
  }),
});
console.log(await response.json());`,
  },
];

/** The Webhooks and logs page: checking one email's status, matching GET /v1/emails/{id}. */
export const statusCheckSamples: readonly CodeVariant[] = [
  {
    language: 'cURL',
    code: `curl ${API_ORIGIN}/v1/emails/8c0b6f2e-… \\
  -H "Authorization: Bearer ${KEY}"

# {
#   "id": "8c0b6f2e-…",
#   "status": "delivered",
#   "to": ["abebe@example.com"],
#   "subject": "Your login code",
#   "sent_at": "2026-12-08T09:14:03Z",
#   "error": null
# }`,
  },
  {
    language: 'Python',
    code: `import requests

response = requests.get(
    "${API_ORIGIN}/v1/emails/8c0b6f2e-…",
    headers={"Authorization": "Bearer ${KEY}"},
)
print(response.json()["status"])  # "delivered"`,
  },
  {
    language: 'Node.js',
    code: `const response = await fetch("${API_ORIGIN}/v1/emails/8c0b6f2e-…", {
  headers: { Authorization: "Bearer ${KEY}" },
});
const email = await response.json();
console.log(email.status); // "delivered"`,
  },
];

/** The Domains page: the records Lakio shows for a new domain (three DKIM, one DMARC tip). */
export const dnsRecordSamples: readonly CodeVariant[] = [
  {
    language: 'DNS records',
    code: `; Required: proves you own the domain and lets Amazon sign every email
abc123._domainkey.mail.addispay.et   CNAME   abc123.dkim.amazonses.com
def456._domainkey.mail.addispay.et   CNAME   def456.dkim.amazonses.com
ghi789._domainkey.mail.addispay.et   CNAME   ghi789.dkim.amazonses.com

; Recommended: tells inboxes your domain has a policy (never blocks mail)
_dmarc.mail.addispay.et              TXT     "v=DMARC1; p=none;"`,
  },
];
