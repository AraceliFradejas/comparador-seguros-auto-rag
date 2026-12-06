"""Defino identidades y estados; una ausencia documental nunca acredita una exclusión."""
from enum import StrEnum
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

class Model(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True, allow_inf_nan=False)

class Status(StrEnum):
    INCLUDED='INCLUDED'
    CONDITIONAL='CONDITIONAL'
    OPTIONAL='OPTIONAL'
    EXCLUDED='EXCLUDED'
    UNKNOWN='UNKNOWN'
    CONFLICTING='CONFLICTING'
    TECHNICAL_ERROR='TECHNICAL_ERROR'
    NOT_COMPARABLE='NOT_COMPARABLE'

class Product(Model):
    product_id: str
    label: str
    modality_id: str = 'documentada'
    version: str
    document_ids: tuple[str, ...]

class Criterion(Model):
    criterion_id: str
    family: str
    label: str
    definition: str
    synonyms: tuple[str, ...] = ()
    kind: Literal['boolean','money','distance','duration','territory','category']='boolean'
    unit: str | None = None
    direction: Literal['higher','lower','presence']='presence'
    utility_min: float | None = None
    utility_max: float | None = None
    exploratory: bool = False
    @model_validator(mode='after')
    def bounds(self):
        if self.direction!='presence' and (self.utility_min is None or self.utility_max is None or self.utility_max<=self.utility_min):
            raise ValueError('Defino límites de utilidad antes de puntuar cantidades')
        return self

class Evidence(Model):
    source_id: str
    document_id: str
    product_id: str
    modality_id: str
    version: str
    page_pdf: int = Field(ge=1)
    excerpt: str = Field(min_length=20,max_length=1500)
    source_url: str
    chunk_id: str
    corpus_hash: str

class CoverageCell(Model):
    product_id: str
    modality_id: str
    criterion_id: str
    status: Status
    value: float | str | bool | None = None
    unit: str | None = None
    conditions: tuple[str, ...] = ()
    exclusions: tuple[str, ...] = ()
    evidence_ids: tuple[str, ...] = ()
    explanation: str = ''
    validation_status: Literal['unverified','literal_checked','human_reviewed']='unverified'
    @model_validator(mode='after')
    def supported(self):
        if self.status in {Status.INCLUDED,Status.CONDITIONAL,Status.OPTIONAL,Status.EXCLUDED} and not self.evidence_ids:
            raise ValueError('No afirmo un hecho sin evidencia')
        if self.status==Status.CONFLICTING and len(self.evidence_ids)<2:
            raise ValueError('Conservo las dos evidencias en conflicto')
        if self.status==Status.CONDITIONAL and not self.conditions:
            raise ValueError('Conservo las condiciones')
        return self

class ComparisonResult(Model):
    query_id: str
    question: str = Field(min_length=1,max_length=2000)
    criteria: tuple[Criterion, ...]
    products: tuple[Product, ...]
    cells: tuple[CoverageCell, ...]
    evidence_registry: tuple[Evidence, ...] = ()
    errors: tuple[str, ...] = ()
    corpus_version: str
    schema_version: str = '4.0.0'
    created_at: str
    provider_metadata: tuple[dict, ...] = ()
    mode: str = 'documental'
    @model_validator(mode='after')
    def identities(self):
        products={p.product_id:p for p in self.products}
        criteria={c.criterion_id:c for c in self.criteria}
        registry={e.source_id:e for e in self.evidence_registry}
        if len(products)!=len(self.products) or len(criteria)!=len(self.criteria) or len(registry)!=len(self.evidence_registry):
            raise ValueError('Necesito identificadores únicos')
        keys=set()
        for cell in self.cells:
            key=(cell.product_id,cell.modality_id,cell.criterion_id)
            if key in keys:raise ValueError('No duplico celdas')
            keys.add(key)
            if cell.product_id not in products or cell.criterion_id not in criteria:raise ValueError('Identidad desconocida')
            product=products[cell.product_id]
            if cell.modality_id!=product.modality_id:raise ValueError('Modalidad cruzada')
            for sid in cell.evidence_ids:
                if sid not in registry:raise ValueError('Cita inexistente')
                ev=registry[sid]
                if (ev.product_id,ev.modality_id)!=(cell.product_id,cell.modality_id) or ev.document_id not in product.document_ids:
                    raise ValueError('Evidencia de otro producto o modalidad')
                if ev.corpus_hash!=self.corpus_version:raise ValueError('Corpus incompatible')
        expected={(p.product_id,p.modality_id,c.criterion_id) for p in self.products for c in self.criteria}
        if keys!=expected:raise ValueError('La matriz debe estar completa, también donde no conozco la respuesta')
        return self

class Preference(Model):
    criterion_id: str
    weight: int = Field(default=3,ge=0,le=5,strict=True)
    mandatory: bool = False
    target: float | str | bool | None = None
    # Confirmación explícita de todas las condiciones mostradas; no la infiero del LLM.
    context_confirmed: bool | None = None
    accept_optional: bool = False

class Contribution(Model):
    criterion_id: str
    lower: float
    upper: float
    reason: str
    evidence_ids: tuple[str, ...] = ()

class RankedProduct(Model):
    product_id: str
    eligibility: Literal['ELIGIBLE','PENDING','INELIGIBLE']
    lower_score: float = Field(ge=0,le=100)
    upper_score: float = Field(ge=0,le=100)
    evidence_coverage: float = Field(ge=0,le=100)
    reasons: tuple[str, ...]
    contributions: tuple[Contribution, ...]

class RecommendationResult(Model):
    query_id: str
    preferences: tuple[Preference, ...]
    ranking: tuple[RankedProduct, ...]
    winner: str | None
    shortlist: tuple[str, ...]
    explanation: str
    tolerance: float = 1e-8
    warnings: tuple[str, ...] = ('La puntuación no es una probabilidad, un precio ni calidad global del seguro.',)
