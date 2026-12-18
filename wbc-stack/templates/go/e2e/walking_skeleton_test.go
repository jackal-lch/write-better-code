// Walking Skeleton black-box E2E template.
//
// Copy to e2e/walking_skeleton_test.go and replace the placeholder server wiring
// with your real application bootstrap. Keep this test fast (<2s), zero external
// network, and executed by default under `go test -race ./...` (no build tags).
//
// Rules enforced by this template:
//   - External black-box package (`package e2e_test`).
//   - Edge-only fakes (`httptest.Server` for upstream I/O, `t.TempDir()` for durable state).
//   - Real middle and upper layers wired end-to-end (zero stubbed internal hooks/callbacks).
//   - Public-API-only ID acquisition (zero store backdoors or hardcoded internal IDs).
package e2e_test

import (
	"bytes"
	"context"
	"encoding/json"
	"io"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"
)

// TestWalkingSkeletonPublicFlow exercises a full vertical slice from the public
// HTTP API down to an edge-only upstream httptest.Server and back.
func TestWalkingSkeletonPublicFlow(t *testing.T) {
	ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
	defer cancel()

	// 1. Edge-only fake for outermost upstream I/O boundary (e.g. external HTTP dependency).
	var upstreamHits int
	upstream := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		upstreamHits++
		w.Header().Set("Content-Type", "application/json")
		_, _ = io.WriteString(w, `{"status":"ok"}`)
	}))
	defer upstream.Close()

	// 2. Wire real application layers using t.TempDir() for storage and upstream.URL
	// as the outermost dependency endpoint. Replace newRealHandler with your real app bootstrap.
	dataDir := t.TempDir()
	appServer := httptest.NewServer(newRealHandler(t, dataDir, upstream.URL))
	defer appServer.Close()

	// 3. Drive ONLY public APIs. Acquire every resource/item ID from public responses.
	createBody := bytes.NewBufferString(`{"name":"example"}`)
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, appServer.URL+"/v1/items", createBody)
	if err != nil {
		t.Fatalf("new create request: %v", err)
	}
	req.Header.Set("Content-Type", "application/json")
	resp, err := appServer.Client().Do(req)
	if err != nil {
		t.Fatalf("create item: %v", err)
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusCreated {
		t.Fatalf("expected 201 Created, got %d", resp.StatusCode)
	}
	var created struct {
		ID string `json:"id"`
	}
	if err := json.NewDecoder(resp.Body).Decode(&created); err != nil {
		t.Fatalf("decode created item: %v", err)
	}
	if created.ID == "" {
		t.Fatal("public create API returned empty id")
	}

	// 4. Observe durable state and cross-resource visibility strictly through public GET APIs.
	getReq, err := http.NewRequestWithContext(ctx, http.MethodGet, appServer.URL+"/v1/items/"+created.ID, nil)
	if err != nil {
		t.Fatalf("new get request: %v", err)
	}
	getResp, err := appServer.Client().Do(getReq)
	if err != nil {
		t.Fatalf("get item: %v", err)
	}
	defer getResp.Body.Close()
	if getResp.StatusCode != http.StatusOK {
		t.Fatalf("expected 200 OK, got %d", getResp.StatusCode)
	}
	if upstreamHits == 0 {
		t.Fatal("expected request to reach real edge upstream boundary")
	}
}

// newRealHandler is a placeholder stub showing the template shape.
// Replace this function with your real application constructor wiring
// real storage, orchestration, policy wrappers, and client adapters.
func newRealHandler(t *testing.T, _ string, upstreamURL string) http.Handler {
	t.Helper()
	mux := http.NewServeMux()
	mux.HandleFunc("POST /v1/items", func(w http.ResponseWriter, r *http.Request) {
		resp, err := http.Get(upstreamURL)
		if err != nil {
			http.Error(w, err.Error(), http.StatusBadGateway)
			return
		}
		_ = resp.Body.Close()
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(http.StatusCreated)
		_, _ = io.WriteString(w, `{"id":"item-public-1"}`)
	})
	mux.HandleFunc("GET /v1/items/{id}", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		_, _ = io.WriteString(w, `{"id":"`+r.PathValue("id")+`","status":"ready"}`)
	})
	return mux
}
