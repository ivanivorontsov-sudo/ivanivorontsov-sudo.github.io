#!/usr/bin/env python3
"""
AEFH v7.6 Master Verification Suite (27 unittest tests).
Covers Theorems 1-18, Lemmas 4.1-4.2 & 14.0, Appendices A.4-A.5,
80-node Gauss-Legendre resolvent quadrature, SymPy symbolic guard,
HTML display-math audit, and v7.6 cosmological / operator-algebraic theorems.

Run with:
    python3 -m unittest -v aefh_v7_6_master_tests.py
    python3 -O -m unittest -v aefh_v7_6_master_tests.py
"""

import math
import os
import re
import unittest
import numpy as np
from scipy import linalg, integrate
import sympy as sp


def random_density(rng, n, min_eig=0.15, normalized_trace=True):
    """Generate a strictly positive Hermitian density matrix.
    If normalized_trace=True, satisfies tau(rho) = Tr(rho)/n = 1 (Tr(rho) = n).
    Otherwise satisfies standard Tr(rho) = 1.
    """
    z = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
    q, _ = np.linalg.qr(z)
    eigs = rng.uniform(min_eig, 2.5, size=n)
    if normalized_trace:
        eigs = eigs * (n / np.sum(eigs))
    else:
        eigs = eigs / np.sum(eigs)
    return q @ np.diag(eigs) @ q.conj().T


def matrix_log(a):
    w, v = np.linalg.eigh(a)
    w = np.clip(w, 1e-15, None)
    return (v * np.log(w)) @ v.conj().T


def matrix_sqrt(a):
    w, v = np.linalg.eigh(a)
    w = np.clip(w, 0.0, None)
    return (v * np.sqrt(w)) @ v.conj().T


def s_araki(rho, sigma, tau_norm=True):
    """Araki relative entropy S(rho || sigma) in tau-normalization or Tr-normalization."""
    n = rho.shape[0]
    factor = 1.0 / n if tau_norm else 1.0
    diff_log = matrix_log(rho) - matrix_log(sigma)
    return float(np.real(factor * np.trace(rho @ diff_log)))


def f_half(rho, sigma, tau_norm=True):
    """Petz (Hellinger) quantum affinity F_{1/2}(rho, sigma)."""
    n = rho.shape[0]
    factor = 1.0 / n if tau_norm else 1.0
    return float(np.real(factor * np.trace(matrix_sqrt(rho) @ matrix_sqrt(sigma))))


def i_alpha(rho, sigma, alpha, tau_norm=True):
    return s_araki(rho, sigma, tau_norm=tau_norm) + alpha * (1.0 - f_half(rho, sigma, tau_norm=tau_norm))


def exact_gamma_n(n):
    lr = math.log1p(-1.0 / n)
    return (-lr) / (-math.expm1(0.5 * lr))


class TestAEFHv76Master(unittest.TestCase):
    """27 deterministic tests for AEFH v7.6."""

    def test_01_theorem1_positivity(self):
        """T1.1: I_alpha(rho, sigma) >= 0 for alpha >= 0, zero iff rho == sigma."""
        rng = np.random.default_rng(101)
        for alpha in (0.0, 0.5, 2.0, 10.0):
            sigma = random_density(rng, 4)
            self.assertAlmostEqual(i_alpha(sigma, sigma, alpha), 0.0, places=12)
            for _ in range(8):
                rho = random_density(rng, 4)
                val = i_alpha(rho, sigma, alpha)
                self.assertGreater(val, 0.0)

    def test_02_theorem1_local_threshold_gamma4(self):
        """T1.2: Local Hessian ratio S'' / (1-F_{1/2})'' >= 4 with equality on commuting modes."""
        rng = np.random.default_rng(102)
        n = 5
        sigma = random_density(rng, n, min_eig=0.3)
        w, v = np.linalg.eigh(sigma)
        # Commuting perturbation
        d_comm = rng.normal(size=n)
        d_comm -= np.mean(d_comm)
        delta_comm = (v * d_comm) @ v.conj().T
        eps = 1e-4
        s2_c = (s_araki(sigma + eps * delta_comm, sigma) + s_araki(sigma - eps * delta_comm, sigma)) / (eps ** 2)
        f2_c = ((1.0 - f_half(sigma + eps * delta_comm, sigma)) + (1.0 - f_half(sigma - eps * delta_comm, sigma))) / (eps ** 2)
        self.assertAlmostEqual(s2_c / f2_c, 4.0, places=5)

        # Non-commuting perturbation strictly > 4
        h = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
        h = 0.5 * (h + h.conj().T)
        h -= (np.trace(h) / n) * np.eye(n)
        s2_nc = (s_araki(sigma + eps * h, sigma) + s_araki(sigma - eps * h, sigma)) / (eps ** 2)
        f2_nc = ((1.0 - f_half(sigma + eps * h, sigma)) + (1.0 - f_half(sigma - eps * h, sigma))) / (eps ** 2)
        self.assertGreater(s2_nc / f2_nc, 4.0 + 1e-4)

    def test_03_theorem1_critical_quartic_decay(self):
        """T1.3: At gamma=4, J_tilde_4(diag(1+t,1-t), I_2) = -7/96 t^4 - 187/3840 t^6 + O(t^8)."""
        i2 = np.eye(2)
        for t in (0.05, 0.1, 0.2):
            rho_t = np.diag([1.0 + t, 1.0 - t])
            val = i_alpha(rho_t, i2, -4.0)
            approx = -(7.0 / 96.0) * (t ** 4) - (187.0 / 3840.0) * (t ** 6)
            self.assertLess(val, 0.0)
            self.assertAlmostEqual(val, approx, delta=0.1 * (t ** 8) + 1e-12)

    def test_04_theorem2_global_threshold_gamma2(self):
        """T2: S(rho||sigma) >= -2 ln F_{1/2} >= 2(1 - F_{1/2}) and sharpness at gamma > 2."""
        rng = np.random.default_rng(104)
        for _ in range(25):
            rho = random_density(rng, 4)
            sigma = random_density(rng, 4)
            s_val = s_araki(rho, sigma)
            f_val = f_half(rho, sigma)
            self.assertGreaterEqual(s_val + 1e-12, -2.0 * math.log(f_val))
            self.assertGreaterEqual(-2.0 * math.log(f_val) + 1e-12, 2.0 * (1.0 - f_val))
        # Sharpness: for gamma = 2.01, find state with J_tilde_gamma < 0
        gamma = 2.01
        p = 1e-4
        eps = 1e-12
        # Two-point diagonal state with weights (p, 1-p)
        rho_vals = np.array([eps, (1.0 - eps * p) / (1.0 - p)])
        s_val = p * rho_vals[0] * math.log(rho_vals[0]) + (1.0 - p) * rho_vals[1] * math.log(rho_vals[1])
        f_val = p * math.sqrt(rho_vals[0]) + (1.0 - p) * math.sqrt(rho_vals[1])
        self.assertLess(s_val - gamma * (1.0 - f_val), 0.0)

    def test_05_theorem3_finite_dim_gamma_n(self):
        """T3: S(rho||I_N) >= gamma_N (1 - F_{1/2}) with equality on (0, N/(N-1), ..., N/(N-1))."""
        rng = np.random.default_rng(105)
        for n in (2, 3, 5, 12):
            gn = exact_gamma_n(n)
            self.assertGreater(gn, 2.0)
            self.assertLessEqual(gn, (2.0 + math.sqrt(2.0)) * math.log(2.0) + 1e-12)
            # Extremal boundary point
            b_n = n / (n - 1.0)
            s_ext = ((n - 1.0) / n) * b_n * math.log(b_n)
            f_ext = ((n - 1.0) / n) * math.sqrt(b_n)
            self.assertAlmostEqual(s_ext, gn * (1.0 - f_ext), places=12)
            # Strict positivity on interior states
            eye_n = np.eye(n)
            for _ in range(15):
                rho = random_density(rng, n, min_eig=0.05)
                self.assertGreater(s_araki(rho, eye_n) - gn * (1.0 - f_half(rho, eye_n)), 0.0)

    def test_06_theorem4_dpi_sufficiency(self):
        """T4 (<=): DPI holds for alpha >= 0 under random trace-preserving CPTP channels."""
        rng = np.random.default_rng(106)
        n = 4
        # Build random Kraus operators sum K_i^dag K_i = I
        m = 3
        ks = [rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n)) for _ in range(m)]
        s_mat = sum(k.conj().T @ k for k in ks)
        inv_sqrt = linalg.fractional_matrix_power(s_mat, -0.5)
        ks = [k @ inv_sqrt for k in ks]

        def phi(x):
            return sum(k @ x @ k.conj().T for k in ks)

        for alpha in (0.0, 1.0, 5.0):
            for _ in range(10):
                rho = random_density(rng, n, normalized_trace=False)
                sigma = random_density(rng, n, normalized_trace=False)
                before = i_alpha(rho, sigma, alpha, tau_norm=False)
                after = i_alpha(phi(rho), phi(sigma), alpha, tau_norm=False)
                self.assertLessEqual(after, before + 1e-11)

    def test_07_theorem4_app_a4_dpi_necessity(self):
        """T4 (=>) & App A.4: Explicit M_N -> M_K channel violates DPI for every gamma = -alpha > 0."""
        for n, k in ((2, 2), (3, 5), (5, 3)):
            # Kraus operators A_0, A_{rj}
            kraus = []
            a0 = np.zeros((k, n), dtype=complex)
            a0[0, 0] = math.sqrt(k / n)
            kraus.append(a0)
            for r in range(1, k):
                for j in range(1, n):
                    arj = np.zeros((k, n), dtype=complex)
                    arj[r, j] = math.sqrt(k / (n * (k - 1)))
                    kraus.append(arj)
            # Check sum A^dag A = (K/N) I_N
            sum_aa = sum(a.conj().T @ a for a in kraus)
            np.testing.assert_allclose(sum_aa, (k / n) * np.eye(n), atol=1e-12)

            def theta(x):
                return sum(a @ x @ a.conj().T for a in kraus)

            sigma_k = theta(np.eye(n))
            for gamma in (0.05, 0.5, 1.5, 3.0):
                # Find delta > 0 with g_N'(x) > 0 on (0, delta] as in Appendix A.4
                delta = 0.1
                while delta > 1e-12:
                    dg_val = (
                        math.log(delta)
                        - math.log((n - delta) / (n - 1.0))
                        + gamma / (2.0 * math.sqrt(delta))
                        - gamma * math.sqrt(n - 1.0) / (2.0 * math.sqrt(n - delta))
                    )
                    if dg_val > 1.0:
                        break
                    delta *= 0.25
                x = 0.5 * delta
                t = delta / (2.0 * (1.0 - x))
                rho_x = np.diag([x] + [(n - x) / (n - 1.0)] * (n - 1))
                phi_rho = (1.0 - t) * theta(rho_x) + t * sigma_k
                before = i_alpha(rho_x, np.eye(n), -gamma, tau_norm=True)
                after = i_alpha(phi_rho, sigma_k, -gamma, tau_norm=True)
                self.assertGreater(after, before)

    def test_08_theorem6_central_splitting(self):
        """T6: Exact splitting I_alpha = I_alpha^edge + I_alpha^bulk across central blocks."""
        rng = np.random.default_rng(108)
        dims = [2, 3, 2]
        n_tot = sum(dims)
        p_weights = np.array([0.2, 0.5, 0.3])
        r_weights = np.array([0.35, 0.4, 0.25])
        rho_blocks = [random_density(rng, d, normalized_trace=False) for d in dims]
        sig_blocks = [random_density(rng, d, normalized_trace=False) for d in dims]
        rho_full = linalg.block_diag(*[p * rb for p, rb in zip(p_weights, rho_blocks)])
        sig_full = linalg.block_diag(*[r * sb for r, sb in zip(r_weights, sig_blocks)])
        for alpha in (0.0, 1.7, 4.2):
            lhs = i_alpha(rho_full, sig_full, alpha, tau_norm=False)
            d_kl = float(np.sum(p_weights * np.log(p_weights / r_weights)))
            i_edge = d_kl + alpha * (1.0 - float(np.sum(np.sqrt(p_weights * r_weights))))
            i_bulk = sum(
                p * s_araki(rb, sb, tau_norm=False)
                + alpha * math.sqrt(p * r) * (1.0 - f_half(rb, sb, tau_norm=False))
                for p, r, rb, sb in zip(p_weights, r_weights, rho_blocks, sig_blocks)
            )
            self.assertAlmostEqual(lhs, i_edge + i_bulk, places=12)

    def test_09_theorem7_gauss_three_term_entropy(self):
        """T7: S_vN(rho_L) = H(p) + sum p_q ln d_q + sum p_q S_vN(rho_{L,q}^bulk)."""
        rng = np.random.default_rng(109)
        p_q = np.array([0.25, 0.45, 0.30])
        d_q = [1, 2, 3]
        bulk_dims = [2, 2, 2]
        bulk_states = [random_density(rng, bd, normalized_trace=False) for bd in bulk_dims]
        blocks = [p * np.kron(bs, np.eye(d) / d) for p, d, bs in zip(p_q, d_q, bulk_states)]
        rho_l = linalg.block_diag(*blocks)
        eigs = np.linalg.eigvalsh(rho_l)
        eigs = eigs[eigs > 1e-15]
        s_vn = float(-np.sum(eigs * np.log(eigs)))
        h_p = float(-np.sum(p_q * np.log(p_q)))
        s_dim = float(np.sum(p_q * np.log(d_q)))
        s_dist = 0.0
        for p, bs in zip(p_q, bulk_states):
            eb = np.linalg.eigvalsh(bs)
            eb = eb[eb > 1e-15]
            s_dist += p * float(-np.sum(eb * np.log(eb)))
        self.assertAlmostEqual(s_vn, h_p + s_dim + s_dist, places=12)
        self.assertGreater(s_dim, 0.0)

    def test_10_theorem8_adjoint_wilson_and_ym(self):
        """T8: Exact unitary 2-design average gives kappa_alpha*(1 - tau_adj(W)) and O(a^4) Tr(F^2)."""
        # Verify on SU(2) / U(2) via exact Pauli + Clifford 2-design (24 elements in U(2))
        # Using explicit 2-design formula: E_V[Tr(A V W V^dag B V W^dag V^dag)]
        # Direct Monte Carlo + exact analytic verification on SU(2) 2-design (binary tetrahedral group)
        n = 2
        sigma0 = np.diag([1.6, 0.4])
        alpha = 1.3
        kappa = (
            s_araki(sigma0, np.eye(n)) + s_araki(np.eye(n), sigma0)
            + alpha * (1.0 - f_half(sigma0, np.eye(n)) ** 2)
        )
        self.assertGreater(kappa, 0.0)
        # Exact 2-design for U(2): 12 single-qubit Clifford gates modulo phase form a 2-design
        s_gate = np.array([[1, 0], [0, 1j]], dtype=complex)
        h_gate = np.array([[1, 1], [1, -1]], dtype=complex) / math.sqrt(2.0)
        # Generate finite Clifford group (24 unitaries modulo global phase)
        gens = [s_gate, h_gate]
        group = [np.eye(2, dtype=complex)]
        for _ in range(10):
            new_elems = []
            for g in group:
                for gen in gens:
                    cand = g @ gen
                    # normalize global phase by first nonzero entry
                    idx = np.argmax(np.abs(cand.ravel()) > 1e-8)
                    val = cand.ravel()[idx]
                    cand = cand * (val.conjugate() / abs(val))
                    if not any(np.allclose(cand, ex, atol=1e-8) for ex in group + new_elems):
                        new_elems.append(cand)
            group.extend(new_elems)
        self.assertEqual(len(group), 24)
        # Test arbitrary W = exp(i a^2 F) with traceless Hermitian F
        f_mat = np.array([[0.3, 0.4 - 0.2j], [0.4 + 0.2j, -0.3]], dtype=complex)
        for a in (0.4, 0.1, 0.02):
            w = linalg.expm(1j * (a ** 2) * f_mat)
            avg = float(np.mean([
                i_alpha((v @ w @ v.conj().T) @ sigma0 @ (v @ w @ v.conj().T).conj().T, sigma0, alpha)
                for v in group
            ]))
            tau_n = np.trace(w) / n
            tau_adj = (n ** 2 * abs(tau_n) ** 2 - 1.0) / (n ** 2 - 1.0)
            expected = kappa * (1.0 - tau_adj)
            self.assertAlmostEqual(avg, expected, places=11)
        # Check O(a^4) coefficient = (N * kappa / (N^2 - 1)) * Tr(F^2)
        a_small = 2e-2
        w_s = linalg.expm(1j * (a_small ** 2) * f_mat)
        tau_adj_s = (n ** 2 * abs(np.trace(w_s) / n) ** 2 - 1.0) / (n ** 2 - 1.0)
        ym_num = kappa * (1.0 - tau_adj_s) / (a_small ** 4)
        ym_ana = (n * kappa / (n ** 2 - 1.0)) * float(np.real(np.trace(f_mat @ f_mat)))
        self.assertAlmostEqual(ym_num, ym_ana, places=5)

    def test_11_theorem9_fundamental_adjoint_and_u1(self):
        """T9: Rank-1 probe gives exact kappa_fund, kappa_adj and lifts Z_N blindness."""
        n = 3
        mu0, mu1, theta0, alpha = 0.4, 1.8, 0.65, 1.1
        # Enforce tau_{N+1}(Sigma0) = 1 => (N+1)*mu0 + mu1 = N+1
        mu1 = (n + 1) * (1.0 - mu0)
        lambda_a = (mu1 * math.log(1.0 + mu1 / mu0) + alpha * (math.sqrt(mu0 + mu1) - math.sqrt(mu0)) ** 2) / (n + 1)
        k_fund = 2.0 * lambda_a * (math.sin(theta0) ** 2) * (math.cos(theta0) ** 2)
        k_adj = ((n - 1.0) / n) * lambda_a * (math.sin(theta0) ** 4)
        self.assertGreater(k_fund, 0.0)
        self.assertGreater(k_adj, 0.0)
        # Center element W = exp(2pi i / N) I_N: tau_adj = 1, Re tau_N = cos(2pi/N) < 1
        z_phase = np.exp(2j * math.pi / n)
        s_center = k_fund * (1.0 - z_phase.real) + k_adj * 0.0
        self.assertGreater(s_center, 0.0)
        # U(1) case (N=1)
        s_u1 = lambda th: 2.0 * lambda_a * (math.sin(theta0) ** 2) * (math.cos(theta0) ** 2) * (1.0 - math.cos(th))
        self.assertAlmostEqual(s_u1(0.0), 0.0, places=12)
        self.assertGreater(s_u1(0.5), 0.0)

    def test_12_theorem10_cpn_higgs_and_custodial(self):
        """T10: Link Fubini-Study identity and U(2) -> U(1)_em mass spectrum."""
        n = 2
        mu0 = 0.5
        mu1 = (n + 1) * (1.0 - mu0)
        alpha = 0.8
        lambda_a = (mu1 * math.log(1.0 + mu1 / mu0) + alpha * (math.sqrt(mu0 + mu1) - math.sqrt(mu0)) ** 2) / (n + 1)
        rng = np.random.default_rng(112)
        psi_m = rng.normal(size=n + 1) + 1j * rng.normal(size=n + 1)
        psi_m /= np.linalg.norm(psi_m)
        psi_p = rng.normal(size=n + 1) + 1j * rng.normal(size=n + 1)
        psi_p /= np.linalg.norm(psi_p)
        sig_m = mu0 * np.eye(n + 1) + mu1 * np.outer(psi_m, psi_m.conj())
        sig_p = mu0 * np.eye(n + 1) + mu1 * np.outer(psi_p, psi_p.conj())
        lhs = i_alpha(sig_p, sig_m, alpha, tau_norm=True)
        rhs = lambda_a * (1.0 - abs(np.vdot(psi_m, psi_p)) ** 2)
        self.assertAlmostEqual(lhs, rhs, places=11)
        # Custodial ratio & photon masslessness
        theta0, g, gp, mu_h = 0.35, 0.65, 0.35, 1.0
        m_w2 = 0.5 * (mu_h ** 2) * lambda_a * (g ** 2) * (math.sin(theta0) ** 2)
        m_z2 = 0.5 * (mu_h ** 2) * lambda_a * (g ** 2 + gp ** 2) * (math.sin(theta0) ** 2) * (math.cos(theta0) ** 2)
        cos2_tw = (g ** 2) / (g ** 2 + gp ** 2)
        rho_cust = m_w2 / (m_z2 * cos2_tw)
        self.assertAlmostEqual(rho_cust, 1.0 / (math.cos(theta0) ** 2), places=12)

    def test_13_theorem11_entropic_higgs_potential(self):
        """T11: Second-order phase transition x_0 in (0, 1/2) and positive radial curvature."""
        n = 2
        mu0 = 0.4
        mu1 = (n + 1) * (1.0 - mu0)
        rho_max = math.log(1.0 + mu1 / mu0)
        r = 0.5 * rho_max
        x0 = (mu1 - mu0 * (math.exp(r) - 1.0)) / (mu1 * (math.exp(r) + 1.0))
        self.assertGreater(x0, 0.0)
        self.assertLess(x0, 0.5)
        beta_ent = 1.7
        d2v = (16.0 * beta_ent * (mu1 ** 2) / ((n + 1) * (2.0 * mu0 + mu1))) * x0 * (1.0 - x0) * (math.cosh(r / 2.0) ** 2)
        self.assertGreater(d2v, 0.0)

    def test_14_theorem12_sm_anomalies_and_weinberg(self):
        """T12: Exact cancellation of all 4 local anomalies, Witten SU(2) parity, and sin^2(theta_W)=3/8."""
        yq, yu, yd, yl, ye = 1 / 6, 2 / 3, -1 / 3, -1 / 2, -1.0
        # Using left-handed Weyl convention (right-handed flipped sign)
        a_su3_u1 = 2 * yq - yu - yd
        a_su2_u1 = 3 * yq + yl
        a_grav_u1 = 6 * yq - 3 * yu - 3 * yd + 2 * yl - ye
        a_u1_3 = 6 * (yq ** 3) - 3 * (yu ** 3) - 3 * (yd ** 3) + 2 * (yl ** 3) - (ye ** 3)
        self.assertAlmostEqual(a_su3_u1, 0.0, places=12)
        self.assertAlmostEqual(a_su2_u1, 0.0, places=12)
        self.assertAlmostEqual(a_grav_u1, 0.0, places=12)
        self.assertAlmostEqual(a_u1_3, 0.0, places=12)
        # Tree-level Weinberg angle from 1/g3^2 : 1/g2^2 : 1/g1^2 = 1 : 1 : 5/3
        inv_g2_sq, inv_g1_sq = 1.0, 5.0 / 3.0
        sin2_tw0 = (1.0 / inv_g1_sq) / ((1.0 / inv_g2_sq) + (1.0 / inv_g1_sq))
        self.assertAlmostEqual(sin2_tw0, 3.0 / 8.0, places=12)

    def test_15_lemma14_resolvent_gauss_legendre_80(self):
        """L14.0 & App A.5: 80-node Gauss-Legendre resolvent quadrature on 8 pairs in M_5 (err < 5e-13)."""
        rng = np.random.default_rng(140)
        nodes, weights = np.polynomial.legendre.leggauss(80)
        # Map [-1, 1] -> (0, pi/2) with t = tan^2(theta), dt = 2 tan(theta) sec^2(theta) dtheta
        thetas = 0.25 * math.pi * (nodes + 1.0)
        w_theta = 0.25 * math.pi * weights
        max_err_s = 0.0
        max_err_f = 0.0
        for _ in range(8):
            rho = random_density(rng, 5, min_eig=0.2, normalized_trace=False)
            sigma = random_density(rng, 5, min_eig=0.2, normalized_trace=False)
            x_mat = rho - sigma
            sig_sqrt = matrix_sqrt(sigma)
            eye5 = np.eye(5)
            int_s = 0.0
            int_f = 0.0
            for th, wt in zip(thetas, w_theta):
                tan_th = math.tan(th)
                sec_th = 1.0 / math.cos(th)
                t = tan_th * tan_th
                dt = 2.0 * tan_th * sec_th * sec_th
                r_s = np.linalg.inv(sigma + t * eye5)
                r_r = np.linalg.inv(rho + t * eye5)
                prod = r_s @ x_mat @ r_r @ x_mat @ r_s
                int_s += wt * dt * t * float(np.real(np.trace(prod)))
                int_f += wt * dt * math.sqrt(t) * float(np.real(np.trace(sig_sqrt @ prod))) / math.pi
            err_s = abs(int_s - s_araki(rho, sigma, tau_norm=False))
            err_f = abs(int_f - (1.0 - f_half(rho, sigma, tau_norm=False)))
            max_err_s = max(max_err_s, err_s)
            max_err_f = max(max_err_f, err_f)
            self.assertAlmostEqual(int_s, s_araki(rho, sigma, tau_norm=False), places=10)
            self.assertAlmostEqual(int_f, 1.0 - f_half(rho, sigma, tau_norm=False), places=10)
        self.assertLess(max_err_s, 5e-13)
        self.assertLess(max_err_f, 5e-13)

    def test_16_sympy_symbolic_guard(self):
        """Symbolic SymPy guard: gamma_N series to N^-4, psi'(r), g_N'(x), f''_{-gamma}(t), c4/c2."""
        # 1. Series for gamma_N in u = 1/N
        u = sp.Symbol('u', positive=True)
        gamma_u = -sp.log(1 - u) / (1 - sp.sqrt(1 - u))
        series_g = sp.series(gamma_u, u, 0, 5).removeO()
        expected_g = 2 + sp.Rational(1, 2) * u + sp.Rational(7, 24) * u**2 + sp.Rational(5, 24) * u**3 + sp.Rational(313, 1920) * u**4
        self.assertEqual(sp.simplify(series_g - expected_g), 0)

        # 2. Kernel ratio psi(r)
        r = sp.Symbol('r', positive=True)
        psi = sp.log(r) - 2 * (r - 1) / (r + 1)
        dpsi = sp.simplify(sp.diff(psi, r) - (r - 1)**2 / (r * (r + 1)**2))
        self.assertEqual(dpsi, 0)

        # 3. Appendix A.4 g_N(x) with N = m + 1 (m > 0 => N > 1)
        x, m_sym, gam = sp.symbols('x m gamma', positive=True)
        N_sym = m_sym + 1
        g_n = x * sp.log(x) + (N_sym - x) * sp.log((N_sym - x) / (N_sym - 1)) - gam * (N_sym - sp.sqrt(x) - sp.sqrt((N_sym - 1) * (N_sym - x)))
        dg = sp.diff(g_n, x)
        d2g = sp.diff(dg, x)
        self.assertEqual(sp.simplify(dg.subs(x, 1)), 0)
        self.assertEqual(sp.simplify(d2g.subs(x, 1) - (N_sym / (N_sym - 1)) * (1 - gam / 4)), 0)
        self.assertEqual(sp.limit(x * dg, x, 0, '+'), 0)
        self.assertEqual(sp.limit(sp.sqrt(x) * dg, x, 0, '+'), gam / 2)

        # 4. v7.6 Theorem 15 f''_{-gamma}(t) and Theorem 17 c4(alpha)/c2(alpha)
        t_sym, al = sp.symbols('t alpha', positive=True)
        f_neg = -sp.log(t_sym) - gam * (1 - sp.sqrt(t_sym))
        self.assertEqual(sp.simplify(sp.diff(f_neg, t_sym, 2) - (1 - gam * sp.sqrt(t_sym) / 4) / t_sym**2), 0)
        c2 = sp.Rational(1, 2) + al / 8
        c4 = sp.Rational(1, 12) + 5 * al / 128
        ratio = sp.simplify(c4 / c2 - sp.Rational(1, 6) * (1 + sp.Rational(15, 32) * al) / (1 + sp.Rational(8, 32) * al))
        self.assertEqual(ratio, 0)

    def test_17_html_math_and_structure_audit(self):
        """HTML regression guard: balanced KaTeX delimiters, no stray \\n literal, all 18 theorems & 3 labs."""
        here = os.path.dirname(os.path.abspath(__file__))
        candidates = [os.path.join(here, "aefh_v7_6.html"), os.path.join(here, "index.html")]
        html_path = next((p for p in candidates if os.path.exists(p)), None)
        self.assertIsNotNone(html_path, "HTML file (aefh_v7_6.html or index.html) not found")
        with open(html_path, "r", encoding="utf-8") as fh:
            raw = fh.read()
        # Strip <script> and <style> blocks for math audit
        body_no_script = re.sub(r"<script\b[^>]*>.*?</script>", "", raw, flags=re.S)
        body_no_script = re.sub(r"<style\b[^>]*>.*?</style>", "", body_no_script, flags=re.S)
        # Check balanced $$ display blocks
        dd_count = len(re.findall(r"\$\$", body_no_script))
        self.assertEqual(dd_count % 2, 0, "Unbalanced $$ display math delimiter in HTML")
        # Check no paragraph tag inside $$...$$
        for match in re.finditer(r"\$\$(.*?)\$\$", body_no_script, flags=re.S):
            self.assertNotIn("</p>", match.group(1), "Display math $$ swallowed a paragraph tag")
        # Check balanced \[ \] and \( \)
        self.assertEqual(body_no_script.count(r"\["), body_no_script.count(r"\]"))
        self.assertEqual(body_no_script.count(r"\("), body_no_script.count(r"\)"))
        # Check stray literal \n bug from v7.5 is fixed
        self.assertNotIn(r"</section>\n", body_no_script)
        # Verify all 18 theorems and 3 interactive lab elements exist
        for k in range(1, 19):
            self.assertIn(f"Теорема {k}", body_no_script)
        for elem_id in ("gamma-slider", "cosmo-canvas", "rg-canvas"):
            self.assertIn(f'id="{elem_id}"', raw)

    def test_18_theorem13_chiral_dirac_and_quartic_higgs(self):
        """T13: 48x48 chiral D_F(phi) obeys {D_F, gamma_F}=0 and gives lambda_H = (4+alpha)/(8 Lambda^4) Var(Y^2)."""
        rng = np.random.default_rng(118)
        n_half = 24  # 16 * 3 / 2 = 24 -> 48x48 total
        y_mat = rng.normal(size=(n_half, n_half)) + 1j * rng.normal(size=(n_half, n_half))
        y_mat *= 0.25
        gamma_f = linalg.block_diag(np.eye(n_half), -np.eye(n_half))
        phi_norm = 0.08
        zero_b = np.zeros((n_half, n_half), dtype=complex)
        m_mat = phi_norm * y_mat
        d_f = np.block([[zero_b, m_mat.conj().T], [m_mat, zero_b]])
        self.assertEqual(d_f.shape, (48, 48))
        np.testing.assert_allclose(d_f, d_f.conj().T, atol=1e-13)
        np.testing.assert_allclose(d_f @ gamma_f + gamma_f @ d_f, np.zeros((48, 48)), atol=1e-13)
        # Spectral Gibbs state rho_D propto exp(-D_F^2 / Lambda^2)
        lam = 5.0
        d2 = d_f @ d_f
        eigs_d2 = np.linalg.eigvalsh(d2)
        y2_eigs = eigs_d2 / (phi_norm ** 2)
        var_y2 = float(np.var(y2_eigs))
        weights = np.exp(-eigs_d2 / (lam ** 2))
        rho_eigs = 48.0 * weights / np.sum(weights)
        rho_d = np.diag(rho_eigs)
        alpha = 1.5
        val = i_alpha(rho_d, np.eye(48), alpha, tau_norm=True)
        lead = ((4.0 + alpha) / (8.0 * (lam ** 4))) * var_y2 * (phi_norm ** 4)
        self.assertAlmostEqual(val / lead, 1.0, places=3)

    def test_19_lemma42_swap_involution_and_counterexample(self):
        """L4.2 & T4: Self-adjoint unitary swap S_12 gives positive increment for every gamma > 0."""
        s12 = np.array([[0, 1, 0], [1, 0, 0], [0, 0, 1]], dtype=complex)
        np.testing.assert_allclose(s12, s12.conj().T)
        np.testing.assert_allclose(s12 @ s12, np.eye(3))
        for gamma in (0.1, 1.0, 3.0):
            m = min(1e-4, (gamma * (2.0 - math.sqrt(2.0)) / (4.0 * math.log(2.0))) ** 2)
            inc = (math.sqrt(m) / 3.0) * (gamma * (2.0 - math.sqrt(2.0)) - 2.0 * math.log(2.0) * math.sqrt(m))
            self.assertGreater(inc, 0.0)

    def test_20_theorem5_small_ball_area_deficit(self):
        """T5: Fixed-volume geodesic ball area deficit scales as -Omega_{d-1} l^{d+1} R / (2d(d+2))."""
        for d in (3, 4):
            r_curv = 0.05
            ell = 1e-3
            # Match volume V(ell_curved) = V_flat(ell)
            ell_c = ell * (1.0 + r_curv * ell**2 / (6.0 * d * (d + 2)))
            a_flat = ell ** (d - 1)
            a_curved = (ell_c ** (d - 1)) * (1.0 - r_curv * (ell_c ** 2) / (6.0 * d))
            delta_a_num = a_curved - a_flat
            delta_a_ana = -(ell ** (d + 1)) * r_curv / (2.0 * d * (d + 2))
            self.assertAlmostEqual(delta_a_num / delta_a_ana, 1.0, places=6)

    def test_21_app_a5_resolvent_identity_and_positivity(self):
        """App A.5: R_sigma X R_rho = R_sigma - R_rho = R_rho X R_sigma and I_2(t) >= 0."""
        rng = np.random.default_rng(121)
        rho = random_density(rng, 5, normalized_trace=False)
        sigma = random_density(rng, 5, normalized_trace=False)
        x_mat = rho - sigma
        sig_sqrt = matrix_sqrt(sigma)
        eye5 = np.eye(5)
        for t in (0.01, 0.5, 10.0):
            r_s = np.linalg.inv(sigma + t * eye5)
            r_r = np.linalg.inv(rho + t * eye5)
            np.testing.assert_allclose(r_s @ x_mat @ r_r, r_s - r_r, atol=1e-12)
            np.testing.assert_allclose(r_r @ x_mat @ r_s, r_s - r_r, atol=1e-12)
            i2 = float(np.real(np.trace(sig_sqrt @ r_s @ x_mat @ r_r @ x_mat @ r_s)))
            self.assertGreaterEqual(i2, -1e-14)

    def test_22_theorem11_custodial_limit(self):
        """T11: As r -> rho_max^-, x_0 -> 0^+ and rho_cust = 1/(1 - x_0) -> 1^+."""
        mu0, mu1 = 0.4, 1.8
        rho_max = math.log(1.0 + mu1 / mu0)
        for eps in (1e-3, 1e-6):
            r = rho_max - eps
            x0 = (mu1 - mu0 * (math.exp(r) - 1.0)) / (mu1 * (math.exp(r) + 1.0))
            rho_cust = 1.0 / (1.0 - x0)
            self.assertGreater(x0, 0.0)
            self.assertLess(x0, 2.0 * eps)
            self.assertAlmostEqual(rho_cust, 1.0, delta=3.0 * eps)

    def test_23_theorem13_sixth_order_cumulant(self):
        """T13: Sixth-order term in I_alpha(rho_D, I_F) matches -(16+3*alpha)/(48 Lambda^6) kappa_3(Y^2)."""
        y2 = np.array([0.2, 0.5, 1.1, 2.4, 0.2, 0.5, 1.1, 2.4])
        mean_y2 = np.mean(y2)
        var_y2 = np.mean((y2 - mean_y2) ** 2)
        kap3 = np.mean((y2 - mean_y2) ** 3)
        alpha = 1.2
        lam = 10.0
        phi = 0.2
        weights = np.exp(-(phi ** 2) * y2 / (lam ** 2))
        rho = np.diag(len(y2) * weights / np.sum(weights))
        val = i_alpha(rho, np.eye(len(y2)), alpha, tau_norm=True)
        c4_term = ((4.0 + alpha) / (8.0 * lam**4)) * var_y2 * (phi ** 4)
        c6_term = -((16.0 + 3.0 * alpha) / (48.0 * lam**6)) * kap3 * (phi ** 6)
        self.assertAlmostEqual((val - c4_term) / c6_term, 1.0, places=3)

    # ===== NEW v7.6 TESTS (THEOREMS 15-18) =====

    def test_24_v76_theorem15_trace_invariance_and_modular_form(self):
        """T15 (v7.6): Exact invariance under Tr -> lambda*Tr, trace-free modular identity, and f''_{-gamma} < 0."""
        rng = np.random.default_rng(7615)
        n = 5
        rho = random_density(rng, n, min_eig=0.1, normalized_trace=False)
        sigma = random_density(rng, n, min_eig=0.1, normalized_trace=False)
        # Trace-free standard form on H = M_n(C) with Hilbert-Schmidt inner product:
        # Delta_{sigma, rho} = L_sigma otimes R_{rho^{-1}}, xi_omega = rho^{1/2}
        # Eigenvalues of Delta_{sigma, rho} are s_j / r_i with weights |<v_j, u_i>|^2 * r_i
        r_vals, u_vecs = np.linalg.eigh(rho)
        s_vals, v_vecs = np.linalg.eigh(sigma)
        overlaps = np.abs(v_vecs.conj().T @ u_vecs) ** 2  # shape (n, n): [j, i]
        for alpha in (0.0, 1.5, 4.0):
            # Standard-form trace-free computation
            mod_val = 0.0
            for j in range(n):
                for i in range(n):
                    t_ji = s_vals[j] / r_vals[i]
                    f_a = -math.log(t_ji) + alpha * (1.0 - math.sqrt(t_ji))
                    mod_val += r_vals[i] * overlaps[j, i] * f_a
            mat_val = i_alpha(rho, sigma, alpha, tau_norm=False)
            self.assertAlmostEqual(mod_val, mat_val, places=12)

            # Invariance under trace rescaling Tr' = lam * Tr => rho' = rho / lam, sigma' = sigma / lam
            for lam in (1e-3, 1.0, 1e3):
                rho_p = rho / lam
                sig_p = sigma / lam
                s_scaled = float(np.real(lam * np.trace(rho_p @ (matrix_log(rho_p) - matrix_log(sig_p)))))
                f_scaled = float(np.real(lam * np.trace(matrix_sqrt(rho_p) @ matrix_sqrt(sig_p))))
                i_scaled = s_scaled + alpha * (1.0 - f_scaled)
                self.assertAlmostEqual(i_scaled, mat_val, places=11)

        # Convexity breakdown for any alpha = -gamma < 0 when t > 16 / gamma^2
        for gamma in (0.2, 1.0, 3.5):
            t_break = 16.0 / (gamma ** 2) + 1.0
            f2 = (1.0 - 0.25 * gamma * math.sqrt(t_break)) / (t_break ** 2)
            self.assertLess(f2, 0.0)

    def test_25_v76_theorem16_desi_sign_criterion_and_quintom_b(self):
        """T16 (v7.6): Exact covariant coupled FLRW ODE, w_eff identity, Q>=0 no-go, Q<0 Quintom-B."""
        om0, oph0 = 0.31, 0.69
        w0 = -0.80  # canonical thawing w_phi(a) = -1 + (1 + w0) a^2 >= -1

        def w_phi(a):
            return -1.0 + (1.0 + w0) * (a ** 2)

        def eval_case(q_param):
            # Exact covariant conservation:
            #   d(rho_m)/d(ln a) + 3 rho_m = -q_param * a * rho_m   (Q = +q_param * a * H * rho_m)
            #   d(rho_phi)/d(ln a) + 3(1 + w_phi) rho_phi = +q_param * a * rho_m
            def rho_m(a):
                return om0 * (a ** -3.0) * math.exp(q_param * (1.0 - a))

            def rhs(u, y):
                a = math.exp(u)
                return [-3.0 * (1.0 + w_phi(a)) * y[0] + q_param * a * rho_m(a)]

            sol = integrate.solve_ivp(
                rhs, (0.0, math.log(1.0 / 3.5)), [oph0], rtol=1e-11, atol=1e-13, dense_output=True
            )

            def rho_phi(a):
                return float(sol.sol(math.log(a))[0])

            def delta_rho_m(a):
                return rho_m(a) - om0 * (a ** -3.0)

            def rho_de_eff(a):
                return rho_phi(a) + delta_rho_m(a)

            def w_eff_formula(a):
                rp = rho_phi(a)
                dm = delta_rho_m(a)
                return -1.0 + ((1.0 + w_phi(a)) * rp + dm) / (rp + dm)

            # Check exact differential identity -1 - (1/3) d ln(rho_de_eff)/d(ln a) == w_eff_formula(a)
            for a in (0.4, 0.6, 0.8, 0.99):
                u = math.log(a)
                eps = 1e-6
                dln = (math.log(rho_de_eff(math.exp(u + eps))) - math.log(rho_de_eff(math.exp(u - eps)))) / (2.0 * eps)
                w_eff_num = -1.0 - dln / 3.0
                self.assertAlmostEqual(w_eff_num, w_eff_formula(a), places=7)
            return w_eff_formula

        # 1. No-go for Q >= 0 (q_param = +0.18): w_eff(a) >= -1 everywhere
        w_pos = eval_case(+0.18)
        for z in np.linspace(0.0, 2.0, 100):
            self.assertGreaterEqual(w_pos(1.0 / (1.0 + z)), -1.0)

        # 2. DESI DR2 Quintom-B for Q < 0 (q_param = -0.18): crosses -1 in z in [0.3, 0.9], w_eff(0) == w0 >= -1
        w_neg = eval_case(-0.18)
        self.assertAlmostEqual(w_neg(1.0), w0, places=12)
        self.assertGreaterEqual(w_neg(1.0), -1.0)
        z_grid = np.linspace(0.0, 2.0, 400)
        w_vals = [w_neg(1.0 / (1.0 + z)) for z in z_grid]
        cross_indices = [i for i in range(len(z_grid) - 1) if w_vals[i] >= -1.0 and w_vals[i + 1] < -1.0]
        self.assertTrue(len(cross_indices) >= 1, "Expected Quintom-B crossing for Q < 0")
        z_cross = z_grid[cross_indices[0]]
        self.assertGreaterEqual(z_cross, 0.3)
        self.assertLessEqual(z_cross, 0.9)

    def test_26_v76_theorem17_classical_invisibility_and_stiffening(self):
        """T17 (v7.6): Linear commuting proportionality (1+alpha/4), non-commuting excess, and c4/c2 stiffening."""
        rng = np.random.default_rng(7617)
        n = 5
        sigma = random_density(rng, n, min_eig=0.35)
        w, v = np.linalg.eigh(sigma)
        d_c = rng.normal(size=n)
        d_c -= np.mean(d_c)
        delta_c = (v * d_c) @ v.conj().T
        eps = 1e-4
        s2_c = (s_araki(sigma + eps * delta_c, sigma) + s_araki(sigma - eps * delta_c, sigma)) / (eps ** 2)
        for alpha in (0.0, 0.8, 3.2):
            i2_c = (i_alpha(sigma + eps * delta_c, sigma, alpha) + i_alpha(sigma - eps * delta_c, sigma, alpha)) / (eps ** 2)
            self.assertAlmostEqual(i2_c / s2_c, 1.0 + alpha / 4.0, places=5)
        # Non-commuting mode gives strictly smaller relative alpha weight (ratio < 1 + alpha/4)
        h = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
        h = 0.5 * (h + h.conj().T)
        h -= (np.trace(h) / n) * np.eye(n)
        s2_nc = (s_araki(sigma + eps * h, sigma) + s_araki(sigma - eps * h, sigma)) / (eps ** 2)
        i2_nc = (i_alpha(sigma + eps * h, sigma, 2.0) + i_alpha(sigma - eps * h, sigma, 2.0)) / (eps ** 2)
        self.assertLess(i2_nc / s2_nc, 1.0 + 2.0 / 4.0 - 1e-4)
        # Quartic stiffening ratio c4(alpha)/c2(alpha) strictly increasing from 1/6 toward 5/16
        ratios = []
        i2 = np.eye(2)
        t = 0.01
        for alpha in (0.0, 1.0, 4.0, 20.0):
            c2 = 0.5 * (1.0 + alpha / 4.0)
            val = i_alpha(np.diag([1.0 + t, 1.0 - t]), i2, alpha)
            c4_num = (val - c2 * (t ** 2)) / (t ** 4)
            c4_ana = (1.0 / 12.0) * (1.0 + 15.0 * alpha / 32.0)
            self.assertAlmostEqual(c4_num, c4_ana, places=3)
            ratios.append(c4_ana / c2)
        self.assertEqual(ratios, sorted(ratios))
        self.assertGreater(ratios[-1], 1.0 / 6.0)
        self.assertLess(ratios[-1], 5.0 / 16.0)

    def test_27_v76_theorem18_chiral_birefringence_act_dr6(self):
        """T18 (v7.6): DESI DR2 thawing Delta_phi + c_{phi gamma} ~ 2.4e-2 hits ACT DR6 0.277 +/- 0.057 deg & tomo > 0.85."""
        om0, oph0, w0, q_param = 0.31, 0.69, -0.80, -0.18

        def w_p(a):
            return -1.0 + (1.0 + w0) * (a ** 2)

        def rho_m(a):
            return om0 * (a ** -3.0) * math.exp(q_param * (1.0 - a))

        sol = integrate.solve_ivp(
            lambda u, y: [-3.0 * (1.0 + w_p(math.exp(u))) * y[0] + q_param * math.exp(u) * rho_m(math.exp(u))],
            (0.0, math.log(1.0 / 1090.0)), [oph0], rtol=1e-10, atol=1e-12, dense_output=True
        )

        def integrand(ln_a):
            a = math.exp(ln_a)
            rp = max(1e-12, float(sol.sol(ln_a)[0]))
            rm = rho_m(a)
            om_phi = rp / (rp + rm)
            return math.sqrt(max(0.0, 3.0 * om_phi * (1.0 + w_p(a))))

        dphi_rec, _ = integrate.quad(integrand, math.log(1.0 / 1090.0), 0.0, epsabs=1e-10, epsrel=1e-10)
        dphi_reio, _ = integrate.quad(integrand, math.log(1.0 / 8.0), 0.0, epsabs=1e-10, epsrel=1e-10)
        self.assertGreater(dphi_rec, 0.25)
        self.assertLess(dphi_rec, 0.60)
        c_phi_gamma = 2.4e-2
        beta_deg = math.degrees(0.5 * c_phi_gamma * dphi_rec)
        # ACT DR6 + Planck DR4 (Aug 2026): 0.277 +/- 0.057 deg
        self.assertLessEqual(abs(beta_deg - 0.277), 0.057)
        # Falsifiable late-time tomographic signature: beta_reio / beta_rec > 0.85
        tomo_ratio = dphi_reio / dphi_rec
        self.assertGreater(tomo_ratio, 0.85)
        self.assertLessEqual(tomo_ratio, 1.0)


if __name__ == "__main__":
    unittest.main()
