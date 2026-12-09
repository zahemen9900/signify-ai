from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any


def _finite_frames(value: Any, *, field_name: str) -> tuple[tuple[float, ...], ...]:
    if not isinstance(value, Sequence) or isinstance(value, (str, bytes)):
        raise ValueError(f"{field_name} must be a sequence of frames")
    frames: list[tuple[float, ...]] = []
    width: int | None = None
    for row in value:
        if not isinstance(row, Sequence) or isinstance(row, (str, bytes)):
            raise ValueError(f"{field_name} contains a non-frame value")
        frame = tuple(float(item) for item in row)
        if not all(math.isfinite(item) for item in frame):
            raise ValueError(f"{field_name} contains non-finite values")
        if width is None:
            width = len(frame)
        elif len(frame) != width:
            raise ValueError(f"{field_name} has inconsistent frame widths")
        frames.append(frame)
    return tuple(frames)


def _mapping(value: Any) -> Mapping[str, Any]:
    return value if isinstance(value, Mapping) else {}


def _validate_pose_schema(
    poses: tuple[tuple[float, ...], ...], pose_schema_version: str
) -> tuple[tuple[float, ...], ...]:
    expected_width = {"smplx_params_v1": 182}.get(pose_schema_version)
    if expected_width is not None and poses and len(poses[0]) != expected_width:
        raise ValueError(
            f"{pose_schema_version} requires {expected_width} values per frame, "
            f"received {len(poses[0])}"
        )
    return poses


@dataclass(frozen=True)
class RequestMetadata:
    request_id: str
    api_version: str
    model_version: str | None = None


@dataclass(frozen=True)
class UsageMetadata:
    input_characters: int = 0
    input_frames: int = 0
    output_frames: int = 0
    input_duration_seconds: float = 0.0
    output_duration_seconds: float = 0.0
    meter_version: str = ""
    meter_definition_hash: str = ""
    compute_units_milli: int = 0
    compute_units: Decimal = Decimal("0")
    billable: bool = False
    observed_inference_seconds: float = 0.0
    compute_units_remaining_milli: int = 0
    compute_units_remaining: Decimal = Decimal("0")
    compute_units_reset_at: str = ""

    @classmethod
    def from_dict(cls, value: Any) -> UsageMetadata:
        data = value if isinstance(value, Mapping) else {}
        amount = int(data.get("compute_units_milli", 0))
        remaining = int(data.get("compute_units_remaining_milli", 0))
        return cls(
            input_characters=int(data.get("input_characters", 0)),
            input_frames=int(data.get("input_frames", 0)),
            output_frames=int(data.get("output_frames", 0)),
            input_duration_seconds=float(data.get("input_duration_seconds", 0.0)),
            output_duration_seconds=float(data.get("output_duration_seconds", 0.0)),
            meter_version=str(data.get("meter_version") or ""),
            meter_definition_hash=str(data.get("meter_definition_hash") or ""),
            compute_units_milli=amount,
            compute_units=Decimal(amount) / Decimal(1000),
            billable=bool(data.get("billable", False)),
            observed_inference_seconds=float(data.get("observed_inference_seconds", 0.0)),
            compute_units_remaining_milli=remaining,
            compute_units_remaining=Decimal(remaining) / Decimal(1000),
            compute_units_reset_at=str(data.get("compute_units_reset_at") or ""),
        )


@dataclass(frozen=True)
class UsageSummary:
    billing_subject: str
    period: str
    period_start: str
    reset_at: str
    meter_version: str
    granted_mcu: int
    reserved_mcu: int
    consumed_mcu: int
    adjusted_mcu: int
    remaining_mcu: int
    granted: Decimal
    reserved: Decimal
    consumed: Decimal
    adjusted: Decimal
    remaining: Decimal
    billable: bool
    enforcement_enabled: bool
    remaining_is_concurrent_snapshot: bool

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UsageSummary:
        values = {
            name: int(data.get(name, 0))
            for name in (
                "granted_mcu",
                "reserved_mcu",
                "consumed_mcu",
                "adjusted_mcu",
                "remaining_mcu",
            )
        }
        unit = Decimal(1000)
        return cls(
            billing_subject=str(data.get("billing_subject") or ""),
            period=str(data.get("period") or ""),
            period_start=str(data.get("period_start") or ""),
            reset_at=str(data.get("reset_at") or ""),
            meter_version=str(data.get("meter_version") or ""),
            **values,
            granted=Decimal(values["granted_mcu"]) / unit,
            reserved=Decimal(values["reserved_mcu"]) / unit,
            consumed=Decimal(values["consumed_mcu"]) / unit,
            adjusted=Decimal(values["adjusted_mcu"]) / unit,
            remaining=Decimal(values["remaining_mcu"]) / unit,
            billable=bool(data.get("billable", False)),
            enforcement_enabled=bool(data.get("enforcement_enabled", False)),
            remaining_is_concurrent_snapshot=bool(
                data.get("remaining_is_concurrent_snapshot", True)
            ),
        )


@dataclass(frozen=True)
class UsageEvent:
    meter_event_id: str
    request_id: str
    operation: str
    model_version: str
    meter_version: str
    meter_definition_hash: str
    compute_units_milli: int
    compute_units: Decimal
    billable: bool
    status: str
    input_characters: int
    input_frames: int
    output_frames: int
    created_at: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UsageEvent:
        amount = int(data.get("compute_units_milli", 0))
        return cls(
            meter_event_id=str(data.get("meter_event_id") or ""),
            request_id=str(data.get("request_id") or ""),
            operation=str(data.get("operation") or ""),
            model_version=str(data.get("model_version") or ""),
            meter_version=str(data.get("meter_version") or ""),
            meter_definition_hash=str(data.get("meter_definition_hash") or ""),
            compute_units_milli=amount,
            compute_units=Decimal(amount) / Decimal(1000),
            billable=bool(data.get("billable", False)),
            status=str(data.get("status") or ""),
            input_characters=int(data.get("input_characters", 0)),
            input_frames=int(data.get("input_frames", 0)),
            output_frames=int(data.get("output_frames", 0)),
            created_at=str(data.get("created_at") or ""),
        )


@dataclass(frozen=True)
class UsageEventList:
    data: tuple[UsageEvent, ...]
    has_more: bool

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UsageEventList:
        values = data.get("data", [])
        return cls(
            data=tuple(UsageEvent.from_dict(item) for item in values if isinstance(item, Mapping)),
            has_more=bool(data.get("has_more", False)),
        )


@dataclass(frozen=True)
class UsageEstimate:
    operation: str
    model_version: str
    meter_version: str
    meter_definition_hash: str
    compute_units_milli: int
    compute_units: Decimal
    billable: bool
    dimensions: Mapping[str, int]

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> UsageEstimate:
        amount = int(data.get("compute_units_milli", 0))
        dimensions = data.get("dimensions")
        return cls(
            operation=str(data.get("operation") or ""),
            model_version=str(data.get("model_version") or ""),
            meter_version=str(data.get("meter_version") or ""),
            meter_definition_hash=str(data.get("meter_definition_hash") or ""),
            compute_units_milli=amount,
            compute_units=Decimal(amount) / Decimal(1000),
            billable=bool(data.get("billable", False)),
            dimensions={str(key): int(value) for key, value in dimensions.items()}
            if isinstance(dimensions, Mapping)
            else {},
        )


@dataclass(frozen=True)
class AsyncJob:
    """Durable status for a long-running batch, render, or export job."""

    job_id: str
    type: str
    status: str
    input_asset_ids: tuple[str, ...]
    parameters: Mapping[str, str | int | float | bool | None]
    output_asset_id: str | None
    attempts: int
    failure_code: str | None
    project_id: str
    environment: str
    created_at: str
    updated_at: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> AsyncJob:
        raw_ids = data.get("input_asset_ids", [])
        raw_parameters = data.get("parameters", {})
        return cls(
            job_id=str(data.get("job_id") or ""),
            type=str(data.get("type") or ""),
            status=str(data.get("status") or ""),
            input_asset_ids=tuple(str(value) for value in raw_ids)
            if isinstance(raw_ids, Sequence) and not isinstance(raw_ids, (str, bytes))
            else (),
            parameters={str(key): value for key, value in raw_parameters.items()}
            if isinstance(raw_parameters, Mapping)
            else {},
            output_asset_id=str(data["output_asset_id"]) if data.get("output_asset_id") else None,
            attempts=int(data.get("attempts", 0)),
            failure_code=str(data["failure_code"]) if data.get("failure_code") else None,
            project_id=str(data.get("project_id") or ""),
            environment=str(data.get("environment") or ""),
            created_at=str(data.get("created_at") or ""),
            updated_at=str(data.get("updated_at") or ""),
        )


@dataclass(frozen=True)
class Capability:
    name: str
    available: bool
    model_version: str | None = None
    pose_formats: tuple[str, ...] = ()
    maturity: str = "experimental"


@dataclass(frozen=True)
class Capabilities:
    api_version: str
    capabilities: tuple[Capability, ...]
    data_use_policy: Mapping[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Capabilities:
        items = data.get("capabilities", [])
        return cls(
            api_version=str(data.get("api_version") or ""),
            capabilities=tuple(
                Capability(
                    name=str(item.get("name") or ""),
                    available=bool(item.get("available")),
                    model_version=str(item["model_version"]) if item.get("model_version") else None,
                    pose_formats=tuple(str(value) for value in item.get("pose_formats", [])),
                    maturity=str(item.get("maturity") or "experimental"),
                )
                for item in items
                if isinstance(item, Mapping)
            ),
            data_use_policy=data.get("data_use_policy", {})
            if isinstance(data.get("data_use_policy"), Mapping)
            else {},
        )


@dataclass(frozen=True)
class MotionChunk:
    generation_id: str
    index: int
    start_frame: int
    end_frame: int
    poses: tuple[tuple[float, ...], ...]
    pose_format: str
    pose_schema_version: str
    fps: float
    done: bool = False

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> MotionChunk:
        schema = str(data.get("pose_schema_version") or "")
        return cls(
            generation_id=str(data.get("generation_id") or ""),
            index=int(data.get("index", 0)),
            start_frame=int(data.get("start_frame", 0)),
            end_frame=int(data.get("end_frame", -1)),
            poses=_validate_pose_schema(
                _finite_frames(data.get("poses", []), field_name="poses"), schema
            ),
            pose_format=str(data.get("pose_format") or ""),
            pose_schema_version=schema,
            fps=float(data.get("fps", 0.0)),
            done=bool(data.get("done", False)),
        )

    def to_numpy(self) -> Any:
        try:
            import numpy as np
        except ImportError as exc:
            raise ImportError(
                'Install NumPy support with: pip install "signify-ai[numpy]"'
            ) from exc
        return np.asarray(self.poses, dtype=np.float32)


@dataclass(frozen=True)
class TextToSignResult:
    generation_id: str
    poses: tuple[tuple[float, ...], ...]
    pose_format: str
    pose_schema_version: str
    source_fps: float
    output_fps: float
    duration_seconds: float
    validity: tuple[tuple[bool, ...], ...] = ()
    confidence: tuple[tuple[float, ...], ...] = ()
    request: RequestMetadata = field(default_factory=lambda: RequestMetadata("", ""))
    usage: UsageMetadata = field(default_factory=UsageMetadata)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> TextToSignResult:
        request = _mapping(data.get("request"))
        schema = str(data.get("pose_schema_version") or "")
        return cls(
            generation_id=str(data.get("generation_id") or ""),
            poses=_validate_pose_schema(
                _finite_frames(data.get("poses", []), field_name="poses"), schema
            ),
            pose_format=str(data.get("pose_format") or ""),
            pose_schema_version=schema,
            source_fps=float(data.get("source_fps", 0.0)),
            output_fps=float(data.get("output_fps", 0.0)),
            duration_seconds=float(data.get("duration_seconds", 0.0)),
            validity=tuple(tuple(bool(item) for item in row) for row in data.get("validity", [])),
            confidence=tuple(
                tuple(float(item) for item in row) for row in data.get("confidence", [])
            ),
            request=RequestMetadata(
                request_id=str(request.get("request_id") or ""),
                api_version=str(request.get("api_version") or ""),
                model_version=str(request["model_version"])
                if request.get("model_version")
                else None,
            ),
            usage=UsageMetadata.from_dict(data.get("usage")),
        )

    def to_numpy(self) -> Any:
        try:
            import numpy as np
        except ImportError as exc:
            raise ImportError(
                'Install NumPy support with: pip install "signify-ai[numpy]"'
            ) from exc
        return np.asarray(self.poses, dtype=np.float32)


@dataclass(frozen=True)
class SignToTextResult:
    translation_id: str
    text: str
    confidence: float | None
    request: RequestMetadata
    status: str = "completed"
    alternatives: tuple[str, ...] = ()
    quality_label: str = ""
    failure_reason: str | None = None
    confidence_semantics: str = "model_similarity_proxy_not_calibrated_accuracy"
    calibrated_probability: float | None = None
    calibration_version: str | None = None
    calibration_recommendation: str | None = None
    usage: UsageMetadata = field(default_factory=UsageMetadata)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SignToTextResult:
        request = _mapping(data.get("request"))
        confidence = data.get("confidence")
        return cls(
            translation_id=str(data.get("translation_id") or ""),
            text=str(data.get("text") or ""),
            confidence=float(confidence) if confidence is not None else None,
            request=RequestMetadata(
                request_id=str(request.get("request_id") or ""),
                api_version=str(request.get("api_version") or ""),
                model_version=str(request["model_version"])
                if request.get("model_version")
                else None,
            ),
            status=str(data.get("status") or "completed"),
            alternatives=tuple(str(item) for item in data.get("alternatives", [])),
            quality_label=str(data.get("quality_label") or ""),
            failure_reason=(
                str(data["failure_reason"]) if data.get("failure_reason") is not None else None
            ),
            confidence_semantics=str(
                data.get("confidence_semantics") or "model_similarity_proxy_not_calibrated_accuracy"
            ),
            calibrated_probability=(
                float(data["calibrated_probability"])
                if data.get("calibrated_probability") is not None
                else None
            ),
            calibration_version=(
                str(data["calibration_version"])
                if data.get("calibration_version") is not None
                else None
            ),
            calibration_recommendation=(
                str(data["calibration_recommendation"])
                if data.get("calibration_recommendation") is not None
                else None
            ),
            usage=UsageMetadata.from_dict(data.get("usage")),
        )
