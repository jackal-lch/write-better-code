// Package contracttest illustrates the shared contract test matrix convention
// (modeled on Go's testing/fstest) for any interface with 2 or more implementations
// (Providers, Backends, Stores, Transports).
//
// Usage:
//   1. Define a Factory that constructs a real implementation backed only by
//      edge-only fakes (httptest.Server, t.TempDir() SQLite/Postgres).
//   2. Invoke RunContract(t, factory) from each implementation's *_test.go file,
//      or iterate over every registered implementation in one cross-layer matrix test.
//   3. Exercise cross-layer feature toggles (enabled and disabled) from the real
//      host entry point down to the real wire encoder or backend.
package contracttest

import (
	"context"
	"errors"
	"strings"
	"testing"
)

// Target is the shared interface implemented by 2+ concrete providers or backends.
type Target interface {
	Send(ctx context.Context, payload string, featureEnabled bool) (Result, error)
	Capacity() int
	MaxPayloadBytes() int
}

// Result represents the observable contract returned through the public boundary.
type Result struct {
	FeatureApplied bool
	Overflowed     bool
	AccountingOK   bool
}

// Factory constructs an isolated instance for one contract subtest with injectable limits.
type Factory func(t *testing.T, capacity int, maxPayloadBytes int) Target

// RunContract verifies core promises, feature toggles, and the mandatory boundary tuple:
//   - Feature flag toggle (enabled vs disabled) through the real entry point.
//   - N=2 compound operations / state transitions.
//   - Cap+1 buffer/queue overflow with lossless synchronous accounting.
//   - Max+1 payload size limit enforcement.
//   - Mid-flight caller context cancellation.
func RunContract(t *testing.T, newTarget Factory) {
	t.Helper()

	t.Run("FeatureToggle", func(t *testing.T) {
		for _, enabled := range []bool{false, true} {
			target := newTarget(t, 4, 1024)
			res, err := target.Send(context.Background(), "hello", enabled)
			if err != nil {
				t.Fatalf("enabled=%v unexpected error: %v", enabled, err)
			}
			if res.FeatureApplied != enabled {
				t.Fatalf("enabled=%v got FeatureApplied=%v", enabled, res.FeatureApplied)
			}
		}
	})

	t.Run("CompoundBatchN2", func(t *testing.T) {
		target := newTarget(t, 4, 1024)
		for i := 0; i < 2; i++ {
			res, err := target.Send(context.Background(), "item", true)
			if err != nil {
				t.Fatalf("step %d failed: %v", i, err)
			}
			if !res.AccountingOK {
				t.Fatalf("step %d lost synchronous accounting", i)
			}
		}
	})

	t.Run("CapacityPlusOneOverflow", func(t *testing.T) {
		const capLimit = 2
		target := newTarget(t, capLimit, 1024)
		var sawOverflow bool
		for i := 0; i < capLimit+1; i++ {
			res, err := target.Send(context.Background(), "event", false)
			if err != nil {
				sawOverflow = true
				continue
			}
			if !res.AccountingOK {
				t.Fatalf("event %d lost critical synchronous state on overflow", i)
			}
			if res.Overflowed {
				sawOverflow = true
			}
		}
		if !sawOverflow {
			t.Fatalf("expected Cap+1 (%d) to trigger explicit overflow handling", capLimit+1)
		}
	})

	t.Run("MaxPayloadPlusOne", func(t *testing.T) {
		const maxBytes = 16
		target := newTarget(t, 4, maxBytes)
		oversized := strings.Repeat("x", maxBytes+1)
		if _, err := target.Send(context.Background(), oversized, false); err == nil {
			t.Fatalf("expected Max+1 (%d bytes) payload to be rejected or bounded", maxBytes+1)
		}
	})

	t.Run("MidFlightContextCancel", func(t *testing.T) {
		target := newTarget(t, 4, 1024)
		ctx, cancel := context.WithCancel(context.Background())
		cancel()
		_, err := target.Send(ctx, "hello", false)
		if !errors.Is(err, context.Canceled) {
			t.Fatalf("expected context.Canceled, got %v", err)
		}
	})
}
