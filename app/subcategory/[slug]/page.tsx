import { notFound } from 'next/navigation';
import Link from 'next/link';
import { ArrowLeft } from 'lucide-react';
import toolsData from '@/data/tools-index.json';
import subcatsData from '@/data/subcategories.json';
import type { Tool } from '@/types';
import { calculateScoreResult } from '@/lib/scoring';
import { ToolList } from '@/components/tools/ToolList';
import { Breadcrumb } from '@/components/ui/Breadcrumb';
import { FadeIn, GradientText } from '@/components/animations';
import { shouldSkipStaticGen } from '@/lib/static-gen';

type SubcatMeta = { name: string; parent: string; toolCount: number };
const subcats = subcatsData as Record<string, SubcatMeta>;

export const dynamic = 'force-static';

export async function generateStaticParams() {
  if (shouldSkipStaticGen()) return [];
  return Object.keys(subcats)
    .filter((s) => subcats[s].toolCount > 0)
    .map((slug) => ({ slug }));
}

export async function generateMetadata({ params }: { params: { slug: string } }) {
  const sub = subcats[params.slug];
  if (!sub) return { title: 'Not Found' };
  const parentLabel = CATEGORY_NAMES[sub.parent] || sub.parent;
  // 仅同名子分类（如 vector-databases vs vector-db）加父类防重复 title
  const isDuplicateName = Object.values(subcats).filter((s) => s.name === sub.name).length > 1;
  // R48: 去掉 name 里重复的 "AI " 前缀（原模板会生成 "AI Voice Generators AI Tools"）
  const bare = sub.name.replace(/^AI\s+/i, '');
  const lead = isDuplicateName ? `${bare} (${parentLabel.replace(/^AI\s+/i, '')})` : bare;
  const n = sub.toolCount ?? 0;
  // 名称已含 Tools 时不再叠加，避免 "Email Tools Tools"
  const noun = /tools?$/i.test(bare) ? '' : ' Tools';
  const titleCandidates =
    n > 0
      ? [
          `Best ${lead}${noun} 2026: Top ${n} Rated, Hands-On Tested`,
          `Best ${lead}${noun} 2026: Top ${n} Rated & Tested`,
          `${lead}${noun} 2026: ${n} Tested & Ranked`,
          `Best ${lead}${noun} 2026: Ranked & Tested`,
          `Best ${lead}${noun} 2026: Hands-On Reviews`,
        ]
      : [
          `Best ${lead}${noun} 2026: Ranked, Priced, Hands-On Tested`,
          `Best ${lead}${noun} 2026: Ranked, Priced & Tested`,
          `Best ${lead}${noun} 2026: Hands-On Reviews`,
          `${lead}${noun} 2026: Buying Guide & Comparisons`,
          `Best ${lead}${noun} 2026`,
        ];
  const titleInRange = titleCandidates.find((t) => t.length >= 50 && t.length <= 60);
  const title =
    titleInRange ||
    [...titleCandidates].sort((a, b) => Math.abs(a.length - 55) - Math.abs(b.length - 55))[0];
  // R48: desc 120-155，不硬切
  let description = `Compare ${bare.toLowerCase()} tools for 2026: 6-criteria scores, real hands-on tests, pricing, pros and cons, plus clear verdicts.`;
  if (description.length < 120) description += ' Updated with new test data.';
  if (description.length > 155) description = description.slice(0, 152).trimEnd();
  return {
    title,
    description,
    alternates: {
      canonical: `https://www.aitoolcrux.com/subcategory/${params.slug}`,
    },
  };
}

const CATEGORY_NAMES: Record<string, string> = {
  chat: 'AI Chat',
  writing: 'AI Writing',
  image: 'AI Image',
  video: 'AI Video',
  audio: 'AI Audio',
  code: 'AI Coding',
  productivity: 'AI Productivity',
  agent: 'AI Agents',
  'agent-framework': 'Agent Frameworks',
  'agent-runtime': 'Agent Runtime',
  rag: 'RAG',
  dev: 'Dev Tools',
  'dev-tools': 'Dev Tools',
  design: 'Design',
  database: 'Database',
  memory: 'Memory',
  search: 'AI Search',
  observability: 'Observability',
};

export default function SubcategoryPage({ params }: { params: { slug: string } }) {
  const sub = subcats[params.slug];
  if (!sub || sub.toolCount === 0) notFound();

  const tools = (toolsData as Tool[]).filter((t) => (t as any).subcategory === params.slug);

  const parentName = CATEGORY_NAMES[sub.parent] || sub.parent;

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Breadcrumb
          items={[
            { name: 'Home', url: '/' },
            { name: 'Categories', url: '/category' },
            { name: parentName, url: `/category/${sub.parent}` },
            { name: sub.name },
          ]}
        />

        <FadeIn>
          <div className="mb-8">
            <Link
              href={`/category/${sub.parent}`}
              className="inline-flex items-center text-sm text-emerald-600 hover:text-emerald-700 mb-3"
            >
              <ArrowLeft className="w-4 h-4 mr-1" />
              Back to {parentName}
            </Link>
            <h1 className="text-3xl sm:text-4xl font-bold text-gray-900 dark:text-white mb-2">
              Top {sub.toolCount} <GradientText>{sub.name}</GradientText>
            </h1>
            <p className="text-lg text-gray-600 dark:text-gray-400 max-w-3xl">
              We tested and reviewed the best {sub.name.toLowerCase()} tools in 2026. Every tool is
              evaluated on functionality, UX, pricing, and real-world performance.
            </p>
          </div>
        </FadeIn>

        <ToolList tools={tools} />
      </div>
    </div>
  );
}
