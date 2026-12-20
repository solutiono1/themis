import { Suspense } from "react";
import { DossierViewer } from "@/components/DossierViewer";

async function CaseDetailContent({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return <DossierViewer caseId={id} />;
}

export default function CaseDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  return (
    <Suspense
      fallback={
        <div className="rounded-2xl bg-[#111827] border border-slate-800 p-10 text-center font-mono text-sm text-slate-400">
          Loading forensic dossier...
        </div>
      }
    >
      <CaseDetailContent params={params} />
    </Suspense>
  );
}
