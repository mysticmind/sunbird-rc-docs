---
title: "Registries explained"
description: "What an electronic registry is, how registries evolved, the problems they solve, and the principles behind them."
---

# Registries explained

What an electronic registry is, how registries evolved, the problems they solve, and the principles Sunbird RC's
Registry is built on. For where registries are used, see [Use cases](/learn/use-cases#registries).

An electronic registry is a structured & live identification system that gathers, saves, and maintains uniformed updated data or information on an entity, such as a patient, person, employee, student, or facility, and is constantly updated to serve as the entity's "Single Source of Truth'' which is also verifiable.

Registries function as a shared digital infrastructure foundational layer for national digital initiatives by facilitating a common source of verifiable data that can be utilized by any Govt or private entity or system with [consent](/help/terminology#consent) for execution of a digital initiative. Such registries enable consented subjects (people, entities, things) to enroll, manage their record with the necessary degrees of verification, and use third-party services that are built on it by using its authentication and verification services.

Electronic registries are commonly used to increase transparency, reduce fraud, and improve efficiency in various industries. For example, a government might use an electronic land registry to manage property ownership and ensure that property transfers are properly recorded and tracked. A financial institution might use an electronic securities registry to track ownership and facilitate trading of securities.

Overall, electronic registries provide a digital solution for managing information and transactions, making them faster, more efficient, and more secure than traditional paper-based systems.

<YouTube id="r86n8RPemaM" title="Electronic registries" />

## Evolution

The 1st generation of registries were purely a paper-based list maintained in registers. As part of early computerisation, such lists got digitised giving birth to the 2nd generation of registries. They were digitised data, but typically maintained in an internal database.

With the advent of the Internet and smartphones, as more systems went online, data also migrated to 3rd generation portal based systems. They partially addressed liveness and reuse. But such portals can only be used by humans by visiting a portal or mobile app, making it non-scalable and costly by not allowing other systems to access data in an automated and trustworthy manner.

<RegistryEvolution />

4th generation electronic registries solve the three core issues with portal based approach by having open APIs through which digitally signed data is made available for read, search, and subsequent usage. Open APIs allow automated access by external systems, making data use scalable and cost efficient. Digitally signed data available via these APIs brings in tamper-resistance, electronic verifiability, and portability of data. Such registries should be designed to allow viewing and updating of data (with appropriate verification workflow) by the person or entity whose data it is by aligning incentives.

By creating 4th generation electronic registries that allow data to be kept up to date, offering open APIs for consented access, and providing data in digitally signed fashion, countries can dramatically reduce the cost of repeated data collection and maintenance of various master data. Examples of registries include geographical data registry, institution registry, school registry, teacher registry, and so on.

## The problem

With the technological advancements “Digital Registries” are becoming the need of the day in every sector. These registries do not just provide data about entities they are designed for, but enable verification and authentication of the entities, thus making the information stored “reliable “ & “trustworthy”. One of example of the digital registry is AADHAAR- National Identity Registry for India, which enables storing, authentication & online verification of Indian citizens and is widely used for all Government program enrollments, beneficiary verification, and citizen’s identity data validation.

In addition, if these registries are augmented with the capability to issue digitally [verifiable credentials](/help/terminology#verifiable-credential) (VC) enabling verification of the entity/holder in question can turn out to be the solution to “augment trust” & reduce frauds in any sector.

By having verified data within various registries, stakeholders and partners can easily enroll and access these services and benefits, while eliminating the need for repeated data collection and validation. Additionally, the use of open APIs allows other systems to easily onboard users and share data, further streamlining the process.

## Benefits

Electronic Registries can help organizations save time and money, reduce errors, increase security and transparency, and improve their overall data management capabilities. Some of the key benefits of electronic registries are:

1. **Improved transparency:** Electronic registries provide an audit trail, showing who has accessed or updated a record, and when. This can improve accountability, reduce fraud, and increase trust.
2. **Better data management:** Electronic registries can enable organizations to better manage and track different types of assets and transactions, providing more accurate and timely insights into their operations.
3. **Enhanced security:** Electronic registries are typically more secure than paper-based systems, using encryption, access controls, and other measures to protect data from theft, loss, or damage.
4. **Increased efficiency:** Electronic registries can streamline processes, reduce manual effort, and improve turnaround times, helping organizations save time and money.

## Registry vs database

| Registry                                                                                                                                                                                                                                                                                                                              | Database                                                                                                                                                                                                                                                |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| An electronic registry is a structured & live identification system that gathers, saves, and maintains uniformed updated data or information on an entity, such as a patient, person, employee, student, or facility.                                                                                                                 | Database provides a way to simply store and manage the data.                                                                                                                                                                                            |
| Electronic registries have standards/schema-compliant, structured data records with unique IDs, which are accessible via API. The unique ID is present for the record itself and for each element of the entities referenced in the record. Electronic registries provide APIs, that third-party services can use to access the data. | In contrast, databases may have structured data records but may not necessarily be compliant with any standard/schema and may not have unique IDs for each element                                                                                      |
| Electronic registries are constantly updated to serve as the entity's "Single Source of Truth'' which is also verifiable. The data is updated as soon as any change occurs, and the changes are immediately reflected in the registry.                                                                                                | Unlike electronic registries, databases do not always maintain a single source of truth for an entity. Instead, multiple applications and users may have their own copies of the data, which can lead to inconsistencies or discrepancies between them. |

## Design principles

1. **Minimalism and Decentralisation (federated)**\
   Registries should be built for specific purposes containing just enough attributes for serving that purpose. Registries should leverage other existing registries, avoid creating multiple sources of truths, and allowing other federated linked registries to be built on top.
2. **Accountability & Non-repudiability**\
   Complexity is an inherent characteristic of large-scale ecosystems, and solutions can not be trusted and sustained if the authenticity of authorship and validity of contracts can be repudiated. Registry will enable non-repudiation of authorship and contracts as an embedded feature using user authentication and digital signatures.
3. **Empowerment & Self-maintainability**\
   Empowering data owners, by giving them the ability to view, initiate correction and control how their information is accessed or used, by giving them the ability to give and withdraw consent at the attribute level (consent-based architecture).
4. **Security & Consented Access**\
   Ensuring that data is exchanged in a secured manner with well defined privacy rules and in alignment with access allowed by data owner and [issuer](/help/terminology#issuer).
5. **Universal Access & Open APIs**\
   Enable secure digital access and interoperable communication across systems using APIs to ensure seamless integration across diverse systems.

Registries based on these principles will drive data accuracy and build trust in the system among the actors of the ecosystem.
