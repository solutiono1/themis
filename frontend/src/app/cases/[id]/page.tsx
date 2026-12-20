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
        <div className="max-w-[1280px] mx-auto px-4 sm:px-6 lg:px-8 py-12">
          <div className="rounded-xl bg-white border border-[#E5E3DD] p-10 text-center font-mono text-xs text-[#8C8980]">
            Loading forensic dossier...
          </div>
        </div>
      }
    >
      <CaseDetailContent params={params} />
    </Suspense>
  );
}
