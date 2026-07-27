-- =====================================================================
-- CW Policy Assistant — Mock SQL Server Schema
-- DCYF Child Welfare POC (illustrative only)
-- =====================================================================

IF OBJECT_ID('dbo.Visits',     'U') IS NOT NULL DROP TABLE dbo.Visits;
IF OBJECT_ID('dbo.Placements', 'U') IS NOT NULL DROP TABLE dbo.Placements;
IF OBJECT_ID('dbo.Children',   'U') IS NOT NULL DROP TABLE dbo.Children;
IF OBJECT_ID('dbo.Cases',      'U') IS NOT NULL DROP TABLE dbo.Cases;
IF OBJECT_ID('dbo.Caregivers', 'U') IS NOT NULL DROP TABLE dbo.Caregivers;

-- ---------------------------------------------------------------------
-- Cases — the case file (one per active child-welfare engagement)
-- ---------------------------------------------------------------------
CREATE TABLE dbo.Cases (
    CaseId           INT           PRIMARY KEY,
    OpenedDate       DATE          NOT NULL,
    ClosedDate       DATE          NULL,
    Status           VARCHAR(20)   NOT NULL,  -- Open, Closed, OnHold
    CaseworkerId     INT           NOT NULL,
    Office           VARCHAR(40)   NOT NULL,
    NextCourtReview  DATE          NULL,
    IcwaApplicable   BIT           NOT NULL DEFAULT 0
);

-- ---------------------------------------------------------------------
-- Children — PII-bearing
-- ---------------------------------------------------------------------
CREATE TABLE dbo.Children (
    ChildId         INT           PRIMARY KEY,
    CaseId          INT           NOT NULL FOREIGN KEY REFERENCES dbo.Cases(CaseId),
    FirstName       NVARCHAR(80)  NOT NULL,
    LastName        NVARCHAR(80)  NOT NULL,
    DateOfBirth     DATE          NOT NULL,
    Gender          VARCHAR(20)   NULL,
    TribalAffil     NVARCHAR(120) NULL,        -- ICWA-relevant
    SpecialNeeds    NVARCHAR(MAX) NULL
);

-- ---------------------------------------------------------------------
-- Caregivers — foster / kinship / parents
-- ---------------------------------------------------------------------
CREATE TABLE dbo.Caregivers (
    CaregiverId     INT           PRIMARY KEY,
    FullName        NVARCHAR(160) NOT NULL,
    CaregiverType   VARCHAR(20)   NOT NULL,    -- Parent, Kinship, Foster, Group
    LicenseStatus   VARCHAR(30)   NULL,        -- Active, Pending, NotApplicable
    City            NVARCHAR(80)  NULL,
    State           CHAR(2)       NULL,
    Phone           VARCHAR(20)   NULL
);

-- ---------------------------------------------------------------------
-- Placements — placement episodes
-- ---------------------------------------------------------------------
CREATE TABLE dbo.Placements (
    PlacementId     INT           PRIMARY KEY,
    ChildId         INT           NOT NULL FOREIGN KEY REFERENCES dbo.Children(ChildId),
    CaregiverId     INT           NOT NULL FOREIGN KEY REFERENCES dbo.Caregivers(CaregiverId),
    StartDate       DATE          NOT NULL,
    EndDate         DATE          NULL,
    PlacementType   VARCHAR(40)   NOT NULL,    -- Kinship, Foster, Group, Trial-Home-Visit
    EndReason       NVARCHAR(200) NULL,        -- Disruption, Reunification, Adoption, etc.
    IcwaCompliant   BIT           NULL
);

-- ---------------------------------------------------------------------
-- Visits — parent-child / sibling visitation log
-- ---------------------------------------------------------------------
CREATE TABLE dbo.Visits (
    VisitId         INT           PRIMARY KEY,
    ChildId         INT           NOT NULL FOREIGN KEY REFERENCES dbo.Children(ChildId),
    VisitDate       DATETIME      NOT NULL,
    VisitType       VARCHAR(30)   NOT NULL,    -- Parent, Sibling, Sibling-Group
    Attended        BIT           NOT NULL,
    Notes           NVARCHAR(MAX) NULL
);

-- =====================================================================
-- Indexes
-- =====================================================================
CREATE INDEX IX_Children_CaseId    ON dbo.Children(CaseId);
CREATE INDEX IX_Placements_ChildId ON dbo.Placements(ChildId);
CREATE INDEX IX_Visits_ChildId     ON dbo.Visits(ChildId);
