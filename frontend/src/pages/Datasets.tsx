export default function Datasets() {
  return (
    <div>
      <h1 className="page-title">Datasets</h1>
      <div className="bg-white p-4 rounded shadow mb-4">
        <h3 className="font-semibold">Dataset 1: Graduate Admissions</h3>
        <p className="text-sm text-gray-600">Source: Kaggle (mohansacharya/graduate-admissions). 500 records, 7 features. Target: Chance of Admit (continuous).</p>
      </div>
      <div className="bg-white p-4 rounded shadow">
        <h3 className="font-semibold">Dataset 2: Student Performance</h3>
        <p className="text-sm text-gray-600">Source: UCI ML Repository. 395 records, 33 features. Target: G3 final grade (0-20).</p>
      </div>
    </div>
  );
}