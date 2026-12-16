import type { LegalSection } from '../components/templates/LegalPage';
import { contact } from './contact';

/**
 * DRAFTS, written by Claude for a local lawyer to review before launch
 * (docs/product/website.md#legal-legal). They describe Lakio as built and
 * planned in the docs, and avoid rules the owner has not decided yet: refunds
 * and balance expiry wait for BZ-1, the zero-balance rule for BL-5. Every page
 * shows a "draft" note while `legalIsDraft` is true.
 */
export const legalIsDraft = true;
export const legalLastUpdated = '2026-12-16';

export const termsSections: readonly LegalSection[] = [
  {
    heading: 'Who we are and what these terms cover',
    paragraphs: [
      'Lakio is an email delivery service based in Addis Ababa, Ethiopia. These terms are the agreement between Lakio and the business or person who creates an account ("you"). They cover the website, the dashboard, and the API.',
      'By creating an account or using the API, you agree to these terms, the Acceptable Use Policy, and the Privacy Policy.',
    ],
  },
  {
    heading: 'Your account and workspaces',
    paragraphs: [
      'You must give true details when you sign up and keep them up to date. You are responsible for everything done with your account, your team members’ accounts, and your API keys.',
      'Keep your password and API keys secret. If you think a key has leaked, revoke it in the dashboard at once and tell us.',
    ],
  },
  {
    heading: 'Sandbox, review, and live sending',
    paragraphs: [
      'New workspaces start in the sandbox, where test emails are never delivered to real people. To send live, you ask for a review and tell us who you are, which domain you send from, and what you send. We may approve, ask for more information, or decline.',
      'You may only send from domains you own and have verified with Lakio, and only to people who expect your email.',
    ],
  },
  {
    heading: 'Prepaid balance and payment',
    paragraphs: [
      'Lakio is prepaid. You top up your workspace’s balance in Ethiopian birr, and each email sent through live keys is charged from it at the price in force when it is sent. Test emails are free.',
      'An email is charged once Amazon SES accepts it for delivery; an email that fails before that is not charged. Prices include or add VAT as shown on your invoice, and we issue a VAT invoice for every top-up.',
      'Rules for unused balance, including refunds and expiry, are those shown on the Pricing page when you top up.',
    ],
  },
  {
    heading: 'Pausing and closing accounts',
    paragraphs: [
      'To protect every customer’s delivery, we may pause sending at once if your bounces or spam complaints rise too high, if your email breaks the Acceptable Use Policy, or if we receive credible reports of abuse. We will tell you why and what to do next.',
      'You may close your workspace at any time. We may close an account that seriously or repeatedly breaks these terms.',
    ],
  },
  {
    heading: 'Our service and its limits',
    paragraphs: [
      'We work hard to deliver every email, but inbox providers decide what reaches the inbox, and we cannot promise that any email will be delivered or read.',
      'Lakio depends on Amazon Web Services and other providers. We are not responsible for failures outside our reasonable control. As far as the law allows, our total liability to you is limited to the amount you paid us in the three months before the claim.',
    ],
  },
  {
    heading: 'Changes and governing law',
    paragraphs: [
      'We may change these terms. We will tell you about important changes by email before they take effect.',
      'These terms are governed by the laws of the Federal Democratic Republic of Ethiopia.',
    ],
  },
];

export const privacySections: readonly LegalSection[] = [
  {
    heading: 'What this policy covers',
    paragraphs: [
      'This policy explains what personal data Lakio holds, why, and for how long. It covers two groups of people: our customers and their team members, and the people our customers send email to.',
      'For the emails you send through Lakio, you decide who receives them and why, and Lakio processes that data on your behalf.',
    ],
  },
  {
    heading: 'What we hold about customers',
    paragraphs: [
      'Your name, email address, and password (stored scrambled so nobody can read it). Your workspaces, team members, and their roles.',
      'The business details you give us for the go-live review and for VAT invoices, your payment receipts and invoices, and a log of important changes made in your workspace.',
    ],
  },
  {
    heading: 'What we hold about email recipients',
    paragraphs: [
      'For each email: the recipient addresses, sender, subject, content, attachments, and the delivery reports Amazon sends back (delivered, bounced, or marked as spam).',
      'Email content and attachments are erased 90 days after sending. The record of who an email went to and what happened stays in the sender’s logs. Addresses that bounced or complained are kept on the sender’s block list so they are not emailed again.',
    ],
  },
  {
    heading: 'Why we use it',
    paragraphs: [
      'To run the service: sending email, showing logs, billing, and support. To protect every customer’s delivery by reviewing senders and stopping abuse. To meet our legal and tax duties.',
      'We do not sell personal data, and we do not use your recipients’ data for our own marketing.',
    ],
  },
  {
    heading: 'Where it is stored and who else handles it',
    paragraphs: [
      'Lakio’s servers and database are run by a hosting provider in Germany, in the European Union. Emails are delivered through Amazon Web Services’ email service (Amazon SES), currently in the United States, and planned to move to Germany.',
      'These providers handle data only to run Lakio. Sending data across borders follows Ethiopia’s Personal Data Protection Proclamation No. 1321/2024.',
    ],
  },
  {
    heading: 'Cookies',
    paragraphs: [
      'The dashboard uses only the cookies it needs to keep you signed in and to protect forms. The website uses no tracking or advertising cookies.',
    ],
  },
  {
    heading: 'Your rights',
    paragraphs: [
      'You can ask to see, correct, or delete the personal data we hold about you. If you received an email sent through Lakio, contact the sender first; we will help where we can.',
    ],
  },
];

export const acceptableUseSections: readonly LegalSection[] = [
  {
    heading: 'Why this policy exists',
    paragraphs: [
      'Every Lakio customer shares the same sending reputation with inbox providers. One sender’s spam can push everyone’s email into spam folders, so these rules apply to every workspace.',
    ],
  },
  {
    heading: 'Who you may email',
    paragraphs: [
      'Only people who gave you their address and expect your email, such as your own customers receiving login codes, receipts, and account notices.',
      'Never send to bought, rented, shared, or scraped lists, or to addresses you guessed.',
    ],
  },
  {
    heading: 'What you may never send',
    paragraphs: [
      'Spam or unrequested bulk email. Phishing, or email pretending to come from someone else. Malware or links to it. Anything illegal in Ethiopia or in the recipient’s country, including fraud, hate speech, and content that exploits children.',
      'Lakio is built for transactional email today. Newsletters and marketing campaigns are not yet supported.',
    ],
  },
  {
    heading: 'How you must send',
    paragraphs: [
      'Send only from domains you own and have verified. Use honest sender names and subjects. Stop emailing anyone who asks you to stop.',
    ],
  },
  {
    heading: 'What happens if the rules are broken',
    paragraphs: [
      'Lakio watches bounces and spam complaints for every workspace. If they rise too high, or if we find or are told about a breach, we may pause sending at once, ask you to fix the problem, or close the workspace for serious or repeated breaches.',
    ],
  },
];

export const reportAbuseSections: readonly LegalSection[] = [
  {
    heading: 'Where to report',
    paragraphs: [
      `If you received spam, phishing, or any unwanted email sent through Lakio, forward it to ${contact.abuseEmail}.`,
    ],
  },
  {
    heading: 'What to include',
    paragraphs: [
      'The email itself, forwarded as an attachment if you can, so its full headers are kept. The date you received it, and anything else that helps, such as how the sender got your address.',
    ],
  },
  {
    heading: 'What we do',
    paragraphs: [
      'We review every report, identify the sending workspace, and pause it while we investigate if the report is credible. We do not share your address with the sender.',
      `To report a security problem in Lakio itself, write to ${contact.securityEmail} instead.`,
    ],
  },
];
