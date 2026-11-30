{{/* Names, labels and images come from the zollo-app library chart (zollo/platform). */}}
{{- define "navi.name" -}}{{ include "zollo-app.name" . }}{{- end }}
{{- define "navi.fullname" -}}{{ include "zollo-app.fullname" . }}{{- end }}
{{- define "navi.chart" -}}{{ include "zollo-app.chart" . }}{{- end }}
{{- define "navi.labels" -}}{{ include "zollo-app.labels" . }}{{- end }}
{{/* Selector labels for one component: include "navi.selectorLabels" (list . "backend") */}}
{{- define "navi.selectorLabels" -}}{{ include "zollo-app.selectorLabels" . }}{{- end }}
{{- define "navi.tag" -}}{{ include "zollo-app.tag" . }}{{- end }}
{{- define "navi.backendImage" -}}{{ include "zollo-app.image" (list . .Values.image.backend) }}{{- end }}
{{- define "navi.frontendImage" -}}{{ include "zollo-app.image" (list . .Values.image.frontend) }}{{- end }}

{{- define "navi.secretName" -}}
{{- .Values.existingSecret | default (printf "%s-secrets" (include "navi.fullname" .)) }}
{{- end }}

{{- define "navi.postgresHost" -}}
{{- if .Values.postgresql.enabled }}
{{- printf "%s-postgres" (include "navi.fullname" .) }}
{{- else }}
{{- required "externalDatabase.host is required when postgresql.enabled is false" .Values.externalDatabase.host }}
{{- end }}
{{- end }}

{{- define "navi.postgresPort" -}}
{{- if .Values.postgresql.enabled }}5432{{ else }}{{ .Values.externalDatabase.port }}{{ end }}
{{- end }}

{{- define "navi.postgresUser" -}}
{{- if .Values.postgresql.enabled }}{{ .Values.postgresql.user }}{{ else }}{{ .Values.externalDatabase.user }}{{ end }}
{{- end }}

{{- define "navi.postgresDatabase" -}}
{{- if .Values.postgresql.enabled }}{{ .Values.postgresql.database }}{{ else }}{{ .Values.externalDatabase.database }}{{ end }}
{{- end }}

{{/* envFrom shared by the backend and the migration init container */}}
{{- define "navi.envFrom" -}}
- configMapRef:
    name: {{ include "navi.fullname" . }}-config
- secretRef:
    name: {{ include "navi.secretName" . }}
{{- end }}

{{/* Restart pods when the chart-managed config or secret changes */}}
{{- define "navi.configChecksum" -}}
checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}
{{- if not .Values.existingSecret }}
checksum/secret: {{ include (print $.Template.BasePath "/secret.yaml") . | sha256sum }}
{{- end }}
{{- end }}
